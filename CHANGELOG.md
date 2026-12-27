# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-27 (`update`)

### Stable Release
- Promoted to stable `v1.0.0` release.

## [0.1.0] - 2026-12-19

### Added
- Zero-dependency Python 3.10+ core package `resilience_hub` with telemetry models (`models.py`), multi-hazard early-warning alert classifier (`engine.py`), and CLI (`cli.py`, `__main__.py`).
- Support for multi-hazard Indonesian telemetry signals: rainfall (mm/h), river level (m), seismic magnitude (M), wind speed (km/h), and Air Quality Index (AQI / ISPU) across Kalimantan, Sulawesi, NTT, Maluku, Papua, and Sumatra including 3T & GSIH corridors.
- Four-tier Indonesian early-warning alert classification (`Normal`, `Waspada`, `Siaga`, `Awas`) with composite risk scoring and automated matching to regional disaster-resilience startups.
- Sample telemetry dataset (`examples/sample_signals.json`) and Next.js App Router dashboard (`src/app/`, `src/lib/telemetry.ts`) for interactive regional monitoring.
- Unit test suite (`tests/test_engine.py`, `tests/test_cli.py`) and GitHub Actions CI workflow for Python 3.11 and 3.13.
