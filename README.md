# Disaster-Resilience & Regional Startup Telemetry Hub

[![CI](https://github.com/nazafirmansyah/disaster-resilience-telemetry-hub/actions/workflows/ci.yml/badge.svg)](https://github.com/nazafirmansyah/disaster-resilience-telemetry-hub/actions/workflows/ci.yml)
[![Update](https://img.shields.io/badge/Update-2026--12--19-blue.svg)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A multi-hazard early-warning telemetry aggregation engine (Python 3.10+ stdlib) and operational dashboard (Next.js App Router) designed to align with **Kemenekraf** disaster-resilience startup initiatives and regional digital ecosystem equity (**GSIH** / **3T** — *Tertinggal, Terdepan, Terluar*).

---

## Key Features

- **Zero-Dependency Python Core (`resilience_hub/`)**: Pure Python 3.10+ standard library engine for deterministic ingestion, normalization, and hazard classification.
- **Multi-Hazard Signal Coverage**:
  - **Rainfall intensity** (`mm/h`) — flash flood & extreme precipitation detection
  - **River water level** (`m`) — watershed & floodgate monitoring (e.g., DAS Mahakam, DAS Barito, DAS Kapuas)
  - **Seismic magnitude** (`M`) — earthquake early warning
  - **Wind speed** (`km/h`) — extreme wind & coastal gale alerts
  - **Air Quality Index / ISPU** (`AQI`) — peatland haze & wildfire smoke monitoring
- **4-Tier Indonesian Early-Warning Classifier**: Automatically classifies every station and region into **`Normal`**, **`Waspada`**, **`Siaga`**, or **`Awas`** with explainable hazard triggers and composite severity scores.
- **Regional Startup Response Directory**: Matches active regional alerts to vetted local resilience startups (IoT hydrology, drone logistics, solar microgrids, community mesh comms, telemedicine) across Kalimantan, Sumatra, Sulawesi, NTT, Maluku, and Papua (including 3T & GSIH hubs).
- **Next.js App Router Dashboard (`src/`)**: Interactive command-center UI with live alert summary cards, region/3T filters, hazard breakdown badges, and matched startup responder dispatch cards.

---

## Project Structure

```text
disaster-resilience-telemetry-hub/
├── resilience_hub/          # Zero-dependency Python telemetry & early-warning core
│   ├── __init__.py
│   ├── __main__.py
│   ├── models.py            # Region, TelemetrySignal, AlertAssessment, StartupResponder
│   ├── engine.py            # Multi-hazard classifier & regional startup directory
│   └── cli.py               # CLI entry point (evaluate, startups, summary)
├── examples/
│   └── sample_signals.json  # Multi-region Indonesian telemetry payload (Kalimantan & 3T)
├── src/                     # Next.js App Router operational dashboard
│   ├── app/
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   └── page.tsx
│   └── lib/
│       └── telemetry.ts     # Shared TypeScript types, classifier mirror & sample data
├── tests/
│   ├── test_engine.py
│   └── test_cli.py
├── pyproject.toml
├── package.json
└── .github/workflows/ci.yml
```

---

## Quick Start (Python CLI)

No third-party Python dependencies are required (Python 3.10+).

### Run directly via module

```bash
# Evaluate telemetry signals and print a formatted regional briefing
python -m resilience_hub evaluate examples/sample_signals.json

# Export structured JSON assessment for downstream dashboards or webhooks
python -m resilience_hub evaluate examples/sample_signals.json --format json

# Filter only 3T priority regions or minimum alert tier
python -m resilience_hub evaluate examples/sample_signals.json --only-3t --min-level Siaga

# List regional disaster-resilience startups
python -m resilience_hub startups --region "Kalimantan Timur"
```

### Install editable CLI script

```bash
pip install -e . --no-build-isolation
resilience-hub evaluate examples/sample_signals.json
```

### Run Tests

```bash
python -m unittest discover -s tests -v
```

---

## Next.js Dashboard

The frontend dashboard lives in `src/` using the Next.js App Router and TypeScript.

```bash
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) to view the **Disaster-Resilience & Regional Startup Telemetry Hub** dashboard. You can filter by alert tier (`Awas`, `Siaga`, `Waspada`, `Normal`), toggle **3T / GSIH Priority Zones**, inspect per-sensor telemetry readings, and review matched regional startup responders.

---

## Alert Classification Thresholds

| Hazard Metric | Normal | Waspada | Siaga | Awas |
| :--- | :--- | :--- | :--- | :--- |
| Rainfall (`mm/h`) | `< 20` | `20 – 49.9` | `50 – 99.9` | `>= 100` |
| River Level (`m`) | `< 3.0` | `3.0 – 4.49` | `4.5 – 5.99` | `>= 6.0` |
| Seismic (`M`) | `< 4.0` | `4.0 – 4.9` | `5.0 – 5.9` | `>= 6.0` |
| Wind Speed (`km/h`) | `< 40` | `40 – 59.9` | `60 – 79.9` | `>= 80` |
| Air Quality (`AQI`) | `< 100` | `100 – 199` | `200 – 299` | `>= 300` |

---

## License

MIT License — Copyright (c) 2026 Muhammad Naza Firmansyah. See [LICENSE](LICENSE).
