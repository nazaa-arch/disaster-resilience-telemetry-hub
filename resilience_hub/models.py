"""Domain models for regional multi-hazard telemetry and startup responders."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class AlertLevel(str, Enum):
    """Four-tier Indonesian early-warning alert classification."""

    NORMAL = "Normal"
    WASPADA = "Waspada"
    SIAGA = "Siaga"
    AWAS = "Awas"

    @property
    def rank(self) -> int:
        order = {
            AlertLevel.NORMAL: 0,
            AlertLevel.WASPADA: 1,
            AlertLevel.SIAGA: 2,
            AlertLevel.AWAS: 3,
        }
        return order[self]

    @classmethod
    def from_str(cls, raw: str) -> "AlertLevel":
        normalized = raw.strip().lower()
        mapping = {
            "normal": cls.NORMAL,
            "waspada": cls.WASPADA,
            "siaga": cls.SIAGA,
            "awas": cls.AWAS,
        }
        if normalized not in mapping:
            valid = ", ".join(level.value for level in cls)
            raise ValueError(f"Unknown alert level '{raw}'. Expected one of: {valid}")
        return mapping[normalized]


class HazardType(str, Enum):
    """Supported physical telemetry hazard channels."""

    RAINFALL = "rainfall"
    RIVER_LEVEL = "river_level"
    SEISMIC = "seismic"
    WIND_SPEED = "wind_speed"
    AIR_QUALITY = "air_quality"


@dataclass(frozen=True)
class TelemetrySignal:
    """Normalized multi-sensor reading from an Indonesian regional telemetry node."""

    signal_id: str
    station_name: str
    province: str
    district: str
    island: str
    timestamp: str
    is_3t: bool = False
    gsih_hub: bool = False
    rainfall_mm_h: float = 0.0
    river_level_m: float = 0.0
    seismic_magnitude: float = 0.0
    wind_speed_kmh: float = 0.0
    aqi: int = 0
    notes: str = ""

    def __post_init__(self) -> None:
        if not self.signal_id.strip():
            raise ValueError("signal_id must be a non-empty string")
        if not self.province.strip():
            raise ValueError("province must be a non-empty string")
        if self.rainfall_mm_h < 0:
            raise ValueError("rainfall_mm_h cannot be negative")
        if self.river_level_m < 0:
            raise ValueError("river_level_m cannot be negative")
        if self.seismic_magnitude < 0:
            raise ValueError("seismic_magnitude cannot be negative")
        if self.wind_speed_kmh < 0:
            raise ValueError("wind_speed_kmh cannot be negative")
        if self.aqi < 0:
            raise ValueError("aqi cannot be negative")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TelemetrySignal":
        return cls(
            signal_id=str(data["signal_id"]),
            station_name=str(data["station_name"]),
            province=str(data["province"]),
            district=str(data["district"]),
            island=str(data["island"]),
            timestamp=str(data["timestamp"]),
            is_3t=bool(data.get("is_3t", False)),
            gsih_hub=bool(data.get("gsih_hub", False)),
            rainfall_mm_h=float(data.get("rainfall_mm_h", 0.0)),
            river_level_m=float(data.get("river_level_m", 0.0)),
            seismic_magnitude=float(data.get("seismic_magnitude", 0.0)),
            wind_speed_kmh=float(data.get("wind_speed_kmh", 0.0)),
            aqi=int(data.get("aqi", 0)),
            notes=str(data.get("notes", "")),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class HazardFinding:
    """Evaluation output for an individual hazard channel."""

    hazard: HazardType
    metric_label: str
    value: float
    unit: str
    level: AlertLevel
    message: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "hazard": self.hazard.value,
            "metric_label": self.metric_label,
            "value": self.value,
            "unit": self.unit,
            "level": self.level.value,
            "message": self.message,
        }


@dataclass(frozen=True)
class StartupResponder:
    """Regional disaster-resilience startup registered in the response directory."""

    startup_id: str
    name: str
    province: str
    coverage_islands: tuple[str, ...]
    focus_hazards: tuple[HazardType, ...]
    capabilities: tuple[str, ...]
    serves_3t: bool
    gsih_partner: bool
    contact_channel: str
    readiness_minutes: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "startup_id": self.startup_id,
            "name": self.name,
            "province": self.province,
            "coverage_islands": list(self.coverage_islands),
            "focus_hazards": [h.value for h in self.focus_hazards],
            "capabilities": list(self.capabilities),
            "serves_3t": self.serves_3t,
            "gsih_partner": self.gsih_partner,
            "contact_channel": self.contact_channel,
            "readiness_minutes": self.readiness_minutes,
        }


@dataclass(frozen=True)
class AlertAssessment:
    """Aggregated early-warning assessment for a regional telemetry signal."""

    signal_id: str
    station_name: str
    province: str
    district: str
    island: str
    timestamp: str
    is_3t: bool
    gsih_hub: bool
    overall_level: AlertLevel
    composite_score: int
    compound_escalation: bool
    findings: tuple[HazardFinding, ...] = field(default_factory=tuple)
    recommended_actions: tuple[str, ...] = field(default_factory=tuple)
    matched_startups: tuple[StartupResponder, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return {
            "signal_id": self.signal_id,
            "station_name": self.station_name,
            "province": self.province,
            "district": self.district,
            "island": self.island,
            "timestamp": self.timestamp,
            "is_3t": self.is_3t,
            "gsih_hub": self.gsih_hub,
            "overall_level": self.overall_level.value,
            "composite_score": self.composite_score,
            "compound_escalation": self.compound_escalation,
            "findings": [f.to_dict() for f in self.findings],
            "recommended_actions": list(self.recommended_actions),
            "matched_startups": [s.to_dict() for s in self.matched_startups],
        }
