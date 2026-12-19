export type AlertLevel = "Normal" | "Waspada" | "Siaga" | "Awas";

export type HazardType =
  | "rainfall"
  | "river_level"
  | "seismic"
  | "wind_speed"
  | "air_quality";

export interface TelemetrySignal {
  signal_id: string;
  station_name: string;
  province: string;
  district: string;
  island: string;
  timestamp: string;
  is_3t: boolean;
  gsih_hub: boolean;
  rainfall_mm_h: number;
  river_level_m: number;
  seismic_magnitude: number;
  wind_speed_kmh: number;
  aqi: number;
  notes: string;
}

export interface HazardFinding {
  hazard: HazardType;
  metric_label: string;
  value: number;
  unit: string;
  level: AlertLevel;
}

export interface StartupResponder {
  startup_id: string;
  name: string;
  province: string;
  coverage_islands: string[];
  focus_hazards: HazardType[];
  capabilities: string[];
  serves_3t: boolean;
  gsih_partner: boolean;
  contact_channel: string;
  readiness_minutes: number;
}

export interface AlertAssessment {
  signal: TelemetrySignal;
  overall_level: AlertLevel;
  composite_score: number;
  compound_escalation: boolean;
  findings: HazardFinding[];
  matched_startups: StartupResponder[];
}

const LEVEL_RANK: Record<AlertLevel, number> = {
  Normal: 0,
  Waspada: 1,
  Siaga: 2,
  Awas: 3,
};

const THRESHOLDS: Record<HazardType, [number, number, number]> = {
  rainfall: [20, 50, 100],
  river_level: [3.0, 4.5, 6.0],
  seismic: [4.0, 5.0, 6.0],
  wind_speed: [40, 60, 80],
  air_quality: [100, 200, 300],
};

export const STARTUP_DIRECTORY: StartupResponder[] = [
  {
    startup_id: "STR-KAL-01",
    name: "Mahakam HydroSense",
    province: "Kalimantan Timur",
    coverage_islands: ["Kalimantan"],
    focus_hazards: ["rainfall", "river_level"],
    capabilities: [
      "LoRaWAN river-gauge telemetry",
      "Flash-flood watershed modeling",
      "Village siren relay integration",
    ],
    serves_3t: true,
    gsih_partner: true,
    contact_channel: "ops@mahakamhydrosense.id",
    readiness_minutes: 15,
  },
  {
    startup_id: "STR-KAL-02",
    name: "Borneo PeatGuard AI",
    province: "Kalimantan Tengah",
    coverage_islands: ["Kalimantan", "Sumatra"],
    focus_hazards: ["air_quality", "wind_speed"],
    capabilities: [
      "Peatland hotspot & ISPU micro-sensors",
      "Smoke plume dispersion forecasting",
      "Community N95 & air-purifier micro-logistics",
    ],
    serves_3t: true,
    gsih_partner: true,
    contact_channel: "dispatch@borneopeatguard.id",
    readiness_minutes: 20,
  },
  {
    startup_id: "STR-KAL-03",
    name: "Kapuas MeshGrid",
    province: "Kalimantan Barat",
    coverage_islands: ["Kalimantan"],
    focus_hazards: ["rainfall", "river_level", "wind_speed"],
    capabilities: [
      "Solar-powered offline emergency mesh Wi-Fi",
      "Cross-border 3T evacuation alert broadcast",
      "Rapid boat logistics routing",
    ],
    serves_3t: true,
    gsih_partner: false,
    contact_channel: "noc@kapuasmeshgrid.id",
    readiness_minutes: 25,
  },
  {
    startup_id: "STR-NTT-01",
    name: "Timor Wind & Wave Tech",
    province: "Nusa Tenggara Timur",
    coverage_islands: ["Nusa Tenggara", "Maluku"],
    focus_hazards: ["wind_speed", "seismic", "rainfall"],
    capabilities: [
      "Coastal gale & micro-tsunami buoy relays",
      "Island-to-island VHF/satellite alert bridge",
      "Solar cold-chain medicine kits",
    ],
    serves_3t: true,
    gsih_partner: true,
    contact_channel: "alert@timorwindwave.id",
    readiness_minutes: 30,
  },
  {
    startup_id: "STR-SUL-01",
    name: "Celebes QuakeLink",
    province: "Sulawesi Tengah",
    coverage_islands: ["Sulawesi", "Maluku"],
    focus_hazards: ["seismic", "river_level"],
    capabilities: [
      "Low-cost P-wave seismic accelerographs",
      "Automated school & hospital structural check-ins",
      "Drone corridor damage mapping",
    ],
    serves_3t: true,
    gsih_partner: true,
    contact_channel: "ert@celebesquakelink.id",
    readiness_minutes: 15,
  },
  {
    startup_id: "STR-PAP-01",
    name: "Cenderawasih AeroAid",
    province: "Papua",
    coverage_islands: ["Papua", "Maluku"],
    focus_hazards: ["rainfall", "seismic", "wind_speed"],
    capabilities: [
      "Highland VTOL medical & telemetry drone drops",
      "Offline SMS/radio early-warning gateway for 3T",
      "Portable solar power packs",
    ],
    serves_3t: true,
    gsih_partner: true,
    contact_channel: "flightops@cenderawasihaeroaid.id",
    readiness_minutes: 35,
  },
];

export const SAMPLE_SIGNALS: TelemetrySignal[] = [
  {
    signal_id: "SIG-KALTIM-01",
    station_name: "Pos Hidrologi Mahakam Hulu",
    province: "Kalimantan Timur",
    district: "Mahakam Ulu",
    island: "Kalimantan",
    timestamp: "2026-12-19T13:50:00+08:00",
    is_3t: true,
    gsih_hub: true,
    rainfall_mm_h: 88.5,
    river_level_m: 5.4,
    seismic_magnitude: 0.0,
    wind_speed_kmh: 34.0,
    aqi: 48,
    notes: "Hujan lebat persisten di hulu DAS Mahakam memicu kenaikan cepat debit sungai.",
  },
  {
    signal_id: "SIG-KALTENG-02",
    station_name: "Stasiun Gambut Sebangau",
    province: "Kalimantan Tengah",
    district: "Pulang Pisau",
    island: "Kalimantan",
    timestamp: "2026-12-19T13:52:00+07:00",
    is_3t: false,
    gsih_hub: true,
    rainfall_mm_h: 2.0,
    river_level_m: 1.8,
    seismic_magnitude: 0.0,
    wind_speed_kmh: 45.0,
    aqi: 235,
    notes: "Peningkatan partikulat PM2.5 dari titik panas lahan gambut disertai angin kencang.",
  },
  {
    signal_id: "SIG-NTT-03",
    station_name: "Node Pesisir Kupang-Rote",
    province: "Nusa Tenggara Timur",
    district: "Rote Ndao",
    island: "Nusa Tenggara",
    timestamp: "2026-12-19T13:55:00+08:00",
    is_3t: true,
    gsih_hub: true,
    rainfall_mm_h: 32.0,
    river_level_m: 2.1,
    seismic_magnitude: 6.2,
    wind_speed_kmh: 64.0,
    aqi: 35,
    notes: "Guncangan seismik signifikan terdeteksi bersamaan dengan angin kencang pesisir.",
  },
  {
    signal_id: "SIG-SULTENG-04",
    station_name: "Sensor Seismik Lembah Palu",
    province: "Sulawesi Tengah",
    district: "Sigi",
    island: "Sulawesi",
    timestamp: "2026-12-19T13:56:00+08:00",
    is_3t: true,
    gsih_hub: true,
    rainfall_mm_h: 14.0,
    river_level_m: 3.4,
    seismic_magnitude: 4.6,
    wind_speed_kmh: 22.0,
    aqi: 52,
    notes: "Aktivitas seismik moderat dan peningkatan debit anak sungai Palu.",
  },
  {
    signal_id: "SIG-PAPUA-05",
    station_name: "Relay Lembah Baliem 3T",
    province: "Papua",
    district: "Jayawijaya",
    island: "Papua",
    timestamp: "2026-12-19T14:58:00+09:00",
    is_3t: true,
    gsih_hub: false,
    rainfall_mm_h: 58.0,
    river_level_m: 3.8,
    seismic_magnitude: 2.1,
    wind_speed_kmh: 28.0,
    aqi: 29,
    notes: "Potensi banjir bandang dan longsor lokal di jalur distribusi pegunungan.",
  },
  {
    signal_id: "SIG-KALBAR-06",
    station_name: "Pos Pantau Kapuas Perbatasan",
    province: "Kalimantan Barat",
    district: "Kapuas Hulu",
    island: "Kalimantan",
    timestamp: "2026-12-19T13:59:00+07:00",
    is_3t: true,
    gsih_hub: false,
    rainfall_mm_h: 8.5,
    river_level_m: 2.2,
    seismic_magnitude: 0.0,
    wind_speed_kmh: 18.0,
    aqi: 44,
    notes: "Kondisi hidrometeorologi dan kualitas udara stabil.",
  },
];

export function classifyMetric(hazard: HazardType, value: number): AlertLevel {
  const [waspada, siaga, awas] = THRESHOLDS[hazard];
  if (value >= awas) return "Awas";
  if (value >= siaga) return "Siaga";
  if (value >= waspada) return "Waspada";
  return "Normal";
}

function escalateLevel(level: AlertLevel): AlertLevel {
  if (level === "Normal") return "Waspada";
  if (level === "Waspada") return "Siaga";
  return "Awas";
}

export function assessSignal(signal: TelemetrySignal): AlertAssessment {
  const findings: HazardFinding[] = [
    {
      hazard: "rainfall",
      metric_label: "Curah Hujan",
      value: signal.rainfall_mm_h,
      unit: "mm/h",
      level: classifyMetric("rainfall", signal.rainfall_mm_h),
    },
    {
      hazard: "river_level",
      metric_label: "Tinggi Muka Air",
      value: signal.river_level_m,
      unit: "m",
      level: classifyMetric("river_level", signal.river_level_m),
    },
    {
      hazard: "seismic",
      metric_label: "Magnitudo Gempa",
      value: signal.seismic_magnitude,
      unit: "M",
      level: classifyMetric("seismic", signal.seismic_magnitude),
    },
    {
      hazard: "wind_speed",
      metric_label: "Kecepatan Angin",
      value: signal.wind_speed_kmh,
      unit: "km/h",
      level: classifyMetric("wind_speed", signal.wind_speed_kmh),
    },
    {
      hazard: "air_quality",
      metric_label: "ISPU / AQI",
      value: signal.aqi,
      unit: "AQI",
      level: classifyMetric("air_quality", signal.aqi),
    },
  ];

  let overall: AlertLevel = findings.reduce<AlertLevel>(
    (acc, f) => (LEVEL_RANK[f.level] > LEVEL_RANK[acc] ? f.level : acc),
    "Normal"
  );

  let compoundEscalation = false;
  if (overall === "Waspada" || overall === "Siaga") {
    const countAtHighest = findings.filter((f) => f.level === overall).length;
    if (countAtHighest >= 2) {
      overall = escalateLevel(overall);
      compoundEscalation = true;
    }
  }

  const points: Record<AlertLevel, number> = {
    Normal: 0,
    Waspada: 28,
    Siaga: 56,
    Awas: 84,
  };
  const sortedPoints = findings
    .map((f) => points[f.level])
    .sort((a, b) => b - a);
  const base = sortedPoints[0] ?? 0;
  const secondary = sortedPoints
    .slice(1)
    .reduce((sum, s) => sum + Math.floor(s / 4), 0);
  const compositeScore = Math.min(
    100,
    base + secondary + (compoundEscalation ? 8 : 0) + (signal.is_3t && base > 0 ? 6 : 0)
  );

  const activeHazards = new Set<HazardType>(
    findings.filter((f) => f.level !== "Normal").map((f) => f.hazard)
  );

  const matchedStartups =
    overall === "Normal"
      ? []
      : STARTUP_DIRECTORY.filter((startup) => {
          const regionOk =
            startup.province.toLowerCase() === signal.province.toLowerCase() ||
            startup.coverage_islands.some(
              (isl) => isl.toLowerCase() === signal.island.toLowerCase()
            );
          const hazardOk = startup.focus_hazards.some((h) => activeHazards.has(h));
          return regionOk && hazardOk;
        }).slice(0, 3);

  return {
    signal,
    overall_level: overall,
    composite_score: compositeScore,
    compound_escalation: compoundEscalation,
    findings,
    matched_startups: matchedStartups,
  };
}

export function assessAllSignals(signals: TelemetrySignal[]): AlertAssessment[] {
  return signals
    .map(assessSignal)
    .sort(
      (a, b) =>
        LEVEL_RANK[b.overall_level] - LEVEL_RANK[a.overall_level] ||
        b.composite_score - a.composite_score
    );
}
