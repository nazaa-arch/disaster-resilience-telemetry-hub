"""Unit tests for telemetry models and multi-hazard classification engine."""

from pathlib import Path
import unittest

from resilience_hub.engine import (
    TelemetryEngine,
    classify_metric,
    load_signals_from_file,
)
from resilience_hub.models import AlertLevel, HazardType, TelemetrySignal

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLE_FILE = REPO_ROOT / "examples" / "sample_signals.json"


class TestClassifyMetric(unittest.TestCase):
    def test_rainfall_thresholds(self) -> None:
        self.assertEqual(classify_metric(HazardType.RAINFALL, 0.0), AlertLevel.NORMAL)
        self.assertEqual(classify_metric(HazardType.RAINFALL, 20.0), AlertLevel.WASPADA)
        self.assertEqual(classify_metric(HazardType.RAINFALL, 50.0), AlertLevel.SIAGA)
        self.assertEqual(classify_metric(HazardType.RAINFALL, 100.0), AlertLevel.AWAS)

    def test_river_level_thresholds(self) -> None:
        self.assertEqual(classify_metric(HazardType.RIVER_LEVEL, 2.9), AlertLevel.NORMAL)
        self.assertEqual(classify_metric(HazardType.RIVER_LEVEL, 3.0), AlertLevel.WASPADA)
        self.assertEqual(classify_metric(HazardType.RIVER_LEVEL, 4.5), AlertLevel.SIAGA)
        self.assertEqual(classify_metric(HazardType.RIVER_LEVEL, 6.2), AlertLevel.AWAS)

    def test_seismic_wind_and_aqi_thresholds(self) -> None:
        self.assertEqual(classify_metric(HazardType.SEISMIC, 6.1), AlertLevel.AWAS)
        self.assertEqual(classify_metric(HazardType.WIND_SPEED, 65.0), AlertLevel.SIAGA)
        self.assertEqual(classify_metric(HazardType.AIR_QUALITY, 210.0), AlertLevel.SIAGA)
        self.assertEqual(classify_metric(HazardType.AIR_QUALITY, 320.0), AlertLevel.AWAS)


class TestModelsValidation(unittest.TestCase):
    def test_negative_sensor_value_rejected(self) -> None:
        with self.assertRaises(ValueError):
            TelemetrySignal(
                signal_id="SIG-ERR",
                station_name="Test",
                province="Kalimantan Timur",
                district="Kutai",
                island="Kalimantan",
                timestamp="2026-12-19T00:00:00Z",
                rainfall_mm_h=-5.0,
            )

    def test_alert_level_from_str(self) -> None:
        self.assertEqual(AlertLevel.from_str("siaga"), AlertLevel.SIAGA)
        self.assertEqual(AlertLevel.from_str("AWAS"), AlertLevel.AWAS)
        with self.assertRaises(ValueError):
            AlertLevel.from_str("darurat")


class TestTelemetryEngine(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = TelemetryEngine()

    def test_normal_signal_has_no_startup_dispatch(self) -> None:
        signal = TelemetrySignal(
            signal_id="SIG-NORM-01",
            station_name="Pos Kapuas Stabil",
            province="Kalimantan Barat",
            district="Kapuas Hulu",
            island="Kalimantan",
            timestamp="2026-12-19T12:00:00+07:00",
            is_3t=True,
            rainfall_mm_h=5.0,
            river_level_m=1.5,
            aqi=40,
        )
        assessment = self.engine.assess_signal(signal)
        self.assertEqual(assessment.overall_level, AlertLevel.NORMAL)
        self.assertEqual(assessment.composite_score, 0)
        self.assertFalse(assessment.compound_escalation)
        self.assertEqual(assessment.matched_startups, ())

    def test_compound_siaga_escalates_to_awas_and_matches_kalimantan_startup(self) -> None:
        signal = TelemetrySignal(
            signal_id="SIG-COMP-01",
            station_name="Pos Mahakam Hulu",
            province="Kalimantan Timur",
            district="Mahakam Ulu",
            island="Kalimantan",
            timestamp="2026-12-19T13:50:00+08:00",
            is_3t=True,
            gsih_hub=True,
            rainfall_mm_h=80.0,  # Siaga
            river_level_m=5.2,   # Siaga
        )
        assessment = self.engine.assess_signal(signal)
        self.assertEqual(assessment.overall_level, AlertLevel.AWAS)
        self.assertTrue(assessment.compound_escalation)
        self.assertGreaterEqual(assessment.composite_score, 75)
        startup_names = [s.name for s in assessment.matched_startups]
        self.assertIn("Mahakam HydroSense", startup_names)
        self.assertTrue(
            any("Prioritas 3T" in action for action in assessment.recommended_actions)
        )

    def test_compound_waspada_escalates_to_siaga(self) -> None:
        signal = TelemetrySignal(
            signal_id="SIG-COMP-02",
            station_name="Pos Palu",
            province="Sulawesi Tengah",
            district="Sigi",
            island="Sulawesi",
            timestamp="2026-12-19T13:56:00+08:00",
            is_3t=True,
            river_level_m=3.5,       # Waspada
            seismic_magnitude=4.5,   # Waspada
        )
        assessment = self.engine.assess_signal(signal)
        self.assertEqual(assessment.overall_level, AlertLevel.SIAGA)
        self.assertTrue(assessment.compound_escalation)
        self.assertEqual(assessment.matched_startups[0].name, "Celebes QuakeLink")

    def test_sample_file_batch_and_summary(self) -> None:
        signals = load_signals_from_file(SAMPLE_FILE)
        self.assertEqual(len(signals), 6)

        assessments = self.engine.assess_batch(signals)
        self.assertEqual(assessments[0].overall_level, AlertLevel.AWAS)
        self.assertEqual(assessments[-1].overall_level, AlertLevel.NORMAL)

        summary = self.engine.summarize_assessments(assessments)
        self.assertEqual(summary["total_stations"], 6)
        self.assertEqual(summary["active_alerts"], 5)
        self.assertGreaterEqual(summary["affected_3t_stations"], 3)
        self.assertGreaterEqual(summary["engaged_startups_count"], 4)

    def test_list_startups_filters(self) -> None:
        kalimantan = self.engine.list_startups(region="Kalimantan")
        self.assertEqual(len(kalimantan), 3)

        seismic_3t = self.engine.list_startups(hazard="seismic", only_3t=True)
        self.assertTrue(all(s.serves_3t for s in seismic_3t))
        self.assertGreaterEqual(len(seismic_3t), 2)


if __name__ == "__main__":
    unittest.main()
