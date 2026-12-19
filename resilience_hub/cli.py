"""Command-line interface for Disaster-Resilience & Regional Startup Telemetry Hub."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from resilience_hub.engine import TelemetryEngine, load_signals_from_file
from resilience_hub.models import AlertAssessment, AlertLevel, StartupResponder


def _format_text_report(
    assessments: Sequence[AlertAssessment],
    summary: dict[str, object],
) -> str:
    lines: list[str] = []
    lines.append("=== Disaster-Resilience & Regional Startup Telemetry Hub ===")
    counts = summary["counts_by_level"]
    assert isinstance(counts, dict)
    lines.append(
        f"Stations: {summary['total_stations']} | "
        f"Awas: {counts['Awas']} | Siaga: {counts['Siaga']} | "
        f"Waspada: {counts['Waspada']} | Normal: {counts['Normal']} | "
        f"3T Active: {summary['affected_3t_stations']}"
    )
    lines.append("")

    if not assessments:
        lines.append("No stations matched the selected filters.")
        return "\n".join(lines)

    for item in assessments:
        tags: list[str] = []
        if item.is_3t:
            tags.append("3T")
        if item.gsih_hub:
            tags.append("GSIH")
        if item.compound_escalation:
            tags.append("MULTI-HAZARD")
        tag_str = f" [{' | '.join(tags)}]" if tags else ""

        lines.append(
            f"[{item.overall_level.value.upper():7s}] {item.station_name} "
            f"({item.district}, {item.province}){tag_str} — Score: {item.composite_score}/100"
        )
        active_findings = [f for f in item.findings if f.level != AlertLevel.NORMAL]
        if active_findings:
            for finding in active_findings:
                lines.append(
                    f"  - {finding.metric_label}: {finding.value:g} {finding.unit} "
                    f"({finding.level.value})"
                )
        else:
            lines.append("  - Semua parameter sensor berada pada ambang batas aman.")

        if item.matched_startups:
            startup_names = ", ".join(
                f"{s.name} ({s.readiness_minutes}m)" for s in item.matched_startups
            )
            lines.append(f"  - Startup Siaga: {startup_names}")
        lines.append("")

    return "\n".join(lines).rstrip()


def _format_startups_text(startups: Sequence[StartupResponder]) -> str:
    if not startups:
        return "No matching regional disaster-resilience startups found."
    lines = ["=== Regional Disaster-Resilience Startup Directory ==="]
    for s in startups:
        badges = []
        if s.serves_3t:
            badges.append("3T-Ready")
        if s.gsih_partner:
            badges.append("GSIH")
        badge_str = f" [{' / '.join(badges)}]" if badges else ""
        hazards = ", ".join(h.value for h in s.focus_hazards)
        islands = ", ".join(s.coverage_islands)
        lines.append(
            f"- {s.name} ({s.province} | Coverage: {islands}){badge_str} "
            f"— SLA {s.readiness_minutes}m | Hazards: {hazards} | Contact: {s.contact_channel}"
        )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="resilience-hub",
        description=(
            "Multi-hazard early-warning telemetry aggregator & regional startup "
            "response hub for Indonesia (Kalimantan, GSIH & 3T)."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    eval_parser = subparsers.add_parser(
        "evaluate",
        help="Evaluate a JSON telemetry payload and emit early-warning assessments.",
    )
    eval_parser.add_argument(
        "input_file",
        help="Path to telemetry JSON file (e.g. examples/sample_signals.json).",
    )
    eval_parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format (default: text).",
    )
    eval_parser.add_argument(
        "--min-level",
        default="Normal",
        help="Minimum alert level to include (Normal, Waspada, Siaga, Awas).",
    )
    eval_parser.add_argument(
        "--only-3t",
        action="store_true",
        help="Include only 3T priority stations.",
    )

    startup_parser = subparsers.add_parser(
        "startups",
        help="List registered regional disaster-resilience startups.",
    )
    startup_parser.add_argument(
        "--region",
        default=None,
        help="Filter by province or island name (e.g. Kalimantan, Papua).",
    )
    startup_parser.add_argument(
        "--hazard",
        default=None,
        help="Filter by hazard type (rainfall, river_level, seismic, wind_speed, air_quality).",
    )
    startup_parser.add_argument(
        "--only-3t",
        action="store_true",
        help="Show only startups serving 3T regions.",
    )
    startup_parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format (default: text).",
    )

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    engine = TelemetryEngine()

    if args.command == "evaluate":
        try:
            min_level = AlertLevel.from_str(args.min_level)
            signals = load_signals_from_file(args.input_file)
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2

        assessments = engine.assess_batch(signals)
        filtered = [
            a
            for a in assessments
            if a.overall_level.rank >= min_level.rank and (not args.only_3t or a.is_3t)
        ]
        summary = engine.summarize_assessments(filtered)

        if args.format == "json":
            payload = {
                "summary": summary,
                "assessments": [a.to_dict() for a in filtered],
            }
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            print(_format_text_report(filtered, summary))
        return 0

    if args.command == "startups":
        startups = engine.list_startups(
            region=args.region,
            hazard=args.hazard,
            only_3t=args.only_3t,
        )
        if args.format == "json":
            print(json.dumps([s.to_dict() for s in startups], indent=2, ensure_ascii=False))
        else:
            print(_format_startups_text(startups))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
