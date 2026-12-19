"""Unit tests for the resilience_hub CLI."""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import unittest

from resilience_hub.cli import main

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLE_FILE = str(REPO_ROOT / "examples" / "sample_signals.json")


class TestCLI(unittest.TestCase):
    def test_evaluate_json_output(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = main(["evaluate", SAMPLE_FILE, "--format", "json"])
        self.assertEqual(exit_code, 0)

        payload = json.loads(stdout.getvalue())
        self.assertIn("summary", payload)
        self.assertIn("assessments", payload)
        self.assertEqual(payload["summary"]["total_stations"], 6)
        self.assertEqual(payload["assessments"][0]["overall_level"], "Awas")

    def test_evaluate_text_with_filters(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = main(
                ["evaluate", SAMPLE_FILE, "--only-3t", "--min-level", "Siaga"]
            )
        self.assertEqual(exit_code, 0)
        output = stdout.getvalue()
        self.assertIn("Mahakam Hulu", output)
        self.assertNotIn("Kapuas Perbatasan", output)

    def test_evaluate_missing_file_returns_error(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            exit_code = main(["evaluate", "nonexistent_signals.json"])
        self.assertEqual(exit_code, 2)
        self.assertIn("Error:", stderr.getvalue())

    def test_startups_command_json(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = main(
                ["startups", "--region", "Kalimantan", "--only-3t", "--format", "json"]
            )
        self.assertEqual(exit_code, 0)
        startups = json.loads(stdout.getvalue())
        self.assertEqual(len(startups), 3)
        self.assertTrue(all(s["serves_3t"] for s in startups))


if __name__ == "__main__":
    unittest.main()
