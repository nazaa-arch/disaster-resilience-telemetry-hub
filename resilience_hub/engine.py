"""Multi-hazard early-warning classification engine and startup responder directory."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Sequence

from resilience_hub.models import (
    AlertAssessment,
    AlertLevel,
    HazardFinding,
    HazardType,
    StartupResponder,
    TelemetrySignal,
)

# Thresholds ordered as (Waspada, Siaga, Awas)
HAZARD_THRESHOLDS: dict[HazardType, tuple[float, float, float]] = {
    HazardType.RAINFALL: (20.0, 50.0, 100.0),
    HazardType.RIVER_LEVEL: (3.0, 4.5, 6.0),
    HazardType.SEISMIC: (4.0, 5.0, 6.0),
    HazardType.WIND_SPEED: (40.0, 60.0, 80.0),
    HazardType.AIR_QUALITY: (100.0, 200.0, 300.0),
}

HAZARD_METADATA: dict[HazardType, tuple[str, str]] = {
    HazardType.RAINFALL: ("Curah Hujan", "mm/h"),
    HazardType.RIVER_LEVEL: ("Tinggi Muka Air", "m"),
    HazardType.SEISMIC: ("Magnitudo Gempa", "M"),
    HazardType.WIND_SPEED: ("Kecepatan Angin", "km/h"),
    HazardType.AIR_QUALITY: ("Indeks Kualitas Udara (ISPU)", "AQI"),
}

DEFAULT_STARTUPS: tuple[StartupResponder, ...] = (
    StartupResponder(
        startup_id="STR-KAL-01",
        name="Mahakam HydroSense",
        province="Kalimantan Timur",
        coverage_islands=("Kalimantan",),
        focus_hazards=(HazardType.RAINFALL, HazardType.RIVER_LEVEL),
        capabilities=(
            "LoRaWAN river-gauge telemetry",
            "Flash-flood watershed modeling",
            "Village siren relay integration",
        ),
        serves_3t=True,
        gsih_partner=True,
        contact_channel="ops@mahakamhydrosense.id",
        readiness_minutes=15,
    ),
    StartupResponder(
        startup_id="STR-KAL-02",
        name="Borneo PeatGuard AI",
        province="Kalimantan Tengah",
        coverage_islands=("Kalimantan", "Sumatra"),
        focus_hazards=(HazardType.AIR_QUALITY, HazardType.WIND_SPEED),
        capabilities=(
            "Peatland hotspot & ISPU micro-sensors",
            "Smoke plume dispersion forecasting",
            "Community N95 & air-purifier micro-logistics",
        ),
        serves_3t=True,
        gsih_partner=True,
        contact_channel="dispatch@borneopeatguard.id",
        readiness_minutes=20,
    ),
    StartupResponder(
        startup_id="STR-KAL-03",
        name="Kapuas MeshGrid",
        province="Kalimantan Barat",
        coverage_islands=("Kalimantan",),
        focus_hazards=(HazardType.RAINFALL, HazardType.RIVER_LEVEL, HazardType.WIND_SPEED),
        capabilities=(
            "Solar-powered offline emergency mesh Wi-Fi",
            "Cross-border 3T evacuation alert broadcast",
            "Rapid boat logistics routing",
        ),
        serves_3t=True,
        gsih_partner=False,
        contact_channel="noc@kapuasmeshgrid.id",
        readiness_minutes=25,
    ),
    StartupResponder(
        startup_id="STR-NTT-01",
        name="Timor Wind & Wave Tech",
        province="Nusa Tenggara Timur",
        coverage_islands=("Nusa Tenggara", "Maluku"),
        focus_hazards=(HazardType.WIND_SPEED, HazardType.SEISMIC, HazardType.RAINFALL),
        capabilities=(
            "Coastal gale & micro-tsunami buoy relays",
            "Island-to-island VHF/satellite alert bridge",
            "Solar cold-chain medicine kits",
        ),
        serves_3t=True,
        gsih_partner=True,
        contact_channel="alert@timorwindwave.id",
        readiness_minutes=30,
    ),
    StartupResponder(
        startup_id="STR-SUL-01",
        name="Celebes QuakeLink",
        province="Sulawesi Tengah",
        coverage_islands=("Sulawesi", "Maluku"),
        focus_hazards=(HazardType.SEISMIC, HazardType.RIVER_LEVEL),
        capabilities=(
            "Low-cost P-wave seismic accelerographs",
            "Automated school & hospital structural check-ins",
            "Drone corridor damage mapping",
        ),
        serves_3t=True,
        gsih_partner=True,
        contact_channel="ert@celebesquakelink.id",
        readiness_minutes=15,
    ),
    StartupResponder(
        startup_id="STR-PAP-01",
        name="Cenderawasih AeroAid",
        province="Papua",
        coverage_islands=("Papua", "Maluku"),
        focus_hazards=(HazardType.RAINFALL, HazardType.SEISMIC, HazardType.WIND_SPEED),
        capabilities=(
            "Highland VTOL medical & telemetry drone drops",
            "Offline SMS/radio early-warning gateway for 3T",
            "Portable solar power packs",
        ),
        serves_3t=True,
        gsih_partner=True,
        contact_channel="flightops@cenderawasihaeroaid.id",
        readiness_minutes=35,
    ),
    StartupResponder(
        startup_id="STR-SUM-01",
        name="Andalas FloodWatch",
        province="Sumatra Barat",
        coverage_islands=("Sumatra",),
        focus_hazards=(HazardType.RAINFALL, HazardType.RIVER_LEVEL, HazardType.SEISMIC),
        capabilities=(
            "Lahar & river debris acoustic sensors",
            "Automated BPBD WhatsApp/Telegram alert bots",
            "Community evacuation route mapping",
        ),
        serves_3t=False,
        gsih_partner=True,
        contact_channel="ops@andalasfloodwatch.id",
        readiness_minutes=15,
    ),
)

LEVEL_ACTIONS: dict[AlertLevel, tuple[str, ...]] = {
    AlertLevel.NORMAL: (
        "Pertahankan pemantauan telemetri rutin dan kalibrasi sensor berkala.",
    ),
    AlertLevel.WASPADA: (
        "Aktifkan notifikasi dini ke posko desa, BPBD daerah, dan mitra startup lokal.",
        "Periksa kesiapan daya cadangan surya, kanal komunikasi radio/mesh, dan jalur evakuasi.",
    ),
    AlertLevel.SIAGA: (
        "Siagakan tim respons cepat regional dan pre-posisi logistik darurat di zona terdampak.",
        "Kirim peringatan dini publik multi-kanal (SMS/radio/sirine) terutama untuk wilayah 3T.",
    ),
    AlertLevel.AWAS: (
        "Lakukan aktivasi protokol darurat penuh bersama BPBD, BNPB, dan jejaring startup ketangguhan.",
        "Prioritaskan evakuasi warga rentan, aktivasi jaringan komunikasi offline, dan pengiriman logistik cepat.",
    ),
}


def classify_metric(hazard: HazardType, value: float) -> AlertLevel:
    """Classify a single numeric sensor metric into Normal/Waspada/Siaga/Awas."""
    waspada, siaga, awas = HAZARD_THRESHOLDS[hazard]
    if value >= awas:
        return AlertLevel.AWAS
    if value >= siaga:
        return AlertLevel.SIAGA
    if value >= waspada:
        return AlertLevel.WASPADA
    return AlertLevel.NORMAL


def _escalate_level(level: AlertLevel) -> AlertLevel:
    if level == AlertLevel.NORMAL:
        return AlertLevel.WASPADA
    if level == AlertLevel.WASPADA:
        return AlertLevel.SIAGA
    return AlertLevel.AWAS


def _build_finding(hazard: HazardType, value: float) -> HazardFinding:
    label, unit = HAZARD_METADATA[hazard]
    level = classify_metric(hazard, value)
    if level == AlertLevel.NORMAL:
        message = f"{label} berada pada batas aman ({value:g} {unit})."
    else:
        message = f"{label} mencapai status {level.value} ({value:g} {unit})."
    return HazardFinding(
        hazard=hazard,
        metric_label=label,
        value=value,
        unit=unit,
        level=level,
        message=message,
    )


class TelemetryEngine:
    """Aggregates multi-hazard regional signals and matches disaster-resilience startups."""

    def __init__(self, startups: Sequence[StartupResponder] = DEFAULT_STARTUPS) -> None:
        self._startups: tuple[StartupResponder, ...] = tuple(startups)

    @property
    def startups(self) -> tuple[StartupResponder, ...]:
        return self._startups

    def assess_signal(self, signal: TelemetrySignal) -> AlertAssessment:
        findings = (
            _build_finding(HazardType.RAINFALL, signal.rainfall_mm_h),
            _build_finding(HazardType.RIVER_LEVEL, signal.river_level_m),
            _build_finding(HazardType.SEISMIC, signal.seismic_magnitude),
            _build_finding(HazardType.WIND_SPEED, signal.wind_speed_kmh),
            _build_finding(HazardType.AIR_QUALITY, float(signal.aqi)),
        )

        highest = max(findings, key=lambda f: f.level.rank).level
        compound_escalation = False

        # Compound multi-hazard rule: 2+ concurrent findings at the highest active tier
        # (Waspada or Siaga) escalate the overall alert by one tier.
        if highest in (AlertLevel.WASPADA, AlertLevel.SIAGA):
            at_highest = sum(1 for f in findings if f.level == highest)
            if at_highest >= 2:
                highest = _escalate_level(highest)
                compound_escalation = True

        composite_score = self._compute_score(findings, signal.is_3t, compound_escalation)
        active_hazards = {f.hazard for f in findings if f.level != AlertLevel.NORMAL}
        matched_startups = self._match_startups(signal, active_hazards, highest)

        actions = list(LEVEL_ACTIONS[highest])
        if signal.is_3t and highest != AlertLevel.NORMAL:
            actions.append(
                "Prioritas 3T: aktifkan relay peringatan dini offline/radio dan dukungan ekosistem GSIH."
            )
        if compound_escalation:
            actions.append(
                "Eskalasi multi-bahaya terdeteksi: koordinasikan respons lintas sektor secara serentak."
            )

        return AlertAssessment(
            signal_id=signal.signal_id,
            station_name=signal.station_name,
            province=signal.province,
            district=signal.district,
            island=signal.island,
            timestamp=signal.timestamp,
            is_3t=signal.is_3t,
            gsih_hub=signal.gsih_hub,
            overall_level=highest,
            composite_score=composite_score,
            compound_escalation=compound_escalation,
            findings=findings,
            recommended_actions=tuple(actions),
            matched_startups=matched_startups,
        )

    def assess_batch(self, signals: Iterable[TelemetrySignal]) -> list[AlertAssessment]:
        assessments = [self.assess_signal(sig) for sig in signals]
        assessments.sort(
            key=lambda a: (a.overall_level.rank, a.composite_score, a.is_3t),
            reverse=True,
        )
        return assessments

    def summarize_assessments(self, assessments: Sequence[AlertAssessment]) -> dict[str, object]:
        counts = {level.value: 0 for level in AlertLevel}
        affected_3t = 0
        gsih_monitored = 0
        matched_startup_ids: set[str] = set()

        for assessment in assessments:
            counts[assessment.overall_level.value] += 1
            if assessment.is_3t and assessment.overall_level != AlertLevel.NORMAL:
                affected_3t += 1
            if assessment.gsih_hub:
                gsih_monitored += 1
            for startup in assessment.matched_startups:
                matched_startup_ids.add(startup.startup_id)

        highest_risk = None
        if assessments:
            top = max(assessments, key=lambda a: (a.overall_level.rank, a.composite_score))
            highest_risk = {
                "signal_id": top.signal_id,
                "station_name": top.station_name,
                "province": top.province,
                "overall_level": top.overall_level.value,
                "composite_score": top.composite_score,
            }

        return {
            "total_stations": len(assessments),
            "counts_by_level": counts,
            "active_alerts": len(assessments) - counts[AlertLevel.NORMAL.value],
            "affected_3t_stations": affected_3t,
            "gsih_hub_stations": gsih_monitored,
            "engaged_startups_count": len(matched_startup_ids),
            "highest_risk_station": highest_risk,
        }

    def list_startups(
        self,
        region: str | None = None,
        hazard: str | None = None,
        only_3t: bool = False,
    ) -> list[StartupResponder]:
        results: list[StartupResponder] = []
        region_q = region.strip().lower() if region else None
        hazard_q = hazard.strip().lower() if hazard else None

        for startup in self._startups:
            if only_3t and not startup.serves_3t:
                continue
            if region_q:
                province_match = region_q in startup.province.lower()
                island_match = any(region_q in isl.lower() for isl in startup.coverage_islands)
                if not (province_match or island_match):
                    continue
            if hazard_q:
                if not any(h.value == hazard_q for h in startup.focus_hazards):
                    continue
            results.append(startup)

        return sorted(results, key=lambda s: (not s.serves_3t, s.readiness_minutes, s.name))

    def _compute_score(
        self,
        findings: Sequence[HazardFinding],
        is_3t: bool,
        compound_escalation: bool,
    ) -> int:
        rank_points = {
            AlertLevel.NORMAL: 0,
            AlertLevel.WASPADA: 28,
            AlertLevel.SIAGA: 56,
            AlertLevel.AWAS: 84,
        }
        sorted_ranks = sorted((rank_points[f.level] for f in findings), reverse=True)
        base = sorted_ranks[0] if sorted_ranks else 0
        secondary_bonus = sum(score // 4 for score in sorted_ranks[1:] if score > 0)
        score = base + secondary_bonus
        if compound_escalation:
            score += 8
        if is_3t and base > 0:
            score += 6
        return min(100, score)

    def _match_startups(
        self,
        signal: TelemetrySignal,
        active_hazards: set[HazardType],
        overall_level: AlertLevel,
    ) -> tuple[StartupResponder, ...]:
        if overall_level == AlertLevel.NORMAL:
            return ()

        scored: list[tuple[int, StartupResponder]] = []
        for startup in self._startups:
            island_match = any(
                isl.lower() == signal.island.lower() for isl in startup.coverage_islands
            )
            province_match = startup.province.lower() == signal.province.lower()
            if not (island_match or province_match):
                continue

            hazard_overlap = len(active_hazards.intersection(startup.focus_hazards))
            if active_hazards and hazard_overlap == 0:
                continue

            priority = 0
            if province_match:
                priority += 40
            elif island_match:
                priority += 20
            priority += hazard_overlap * 15
            if signal.is_3t and startup.serves_3t:
                priority += 15
            if signal.gsih_hub and startup.gsih_partner:
                priority += 5
            priority -= startup.readiness_minutes // 10

            scored.append((priority, startup))

        scored.sort(key=lambda item: (-item[0], item[1].readiness_minutes, item[1].name))
        return tuple(startup for _, startup in scored[:3])


def load_signals_from_file(path: str | Path) -> list[TelemetrySignal]:
    """Load telemetry signals from a JSON file (list or object with 'signals' key)."""
    file_path = Path(path)
    raw = json.loads(file_path.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        items = raw.get("signals")
        if not isinstance(items, list):
            raise ValueError("JSON object must contain a 'signals' list")
    elif isinstance(raw, list):
        items = raw
    else:
        raise ValueError("Telemetry JSON must be a list or an object with a 'signals' list")

    return [TelemetrySignal.from_dict(item) for item in items]
