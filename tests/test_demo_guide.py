"""Protect the five-minute portfolio journey against documentation drift."""
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "docs" / "DEMO.md"
README = ROOT / "README.md"


class DemoGuideContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guide = GUIDE.read_text(encoding="utf-8")
        cls.guide_flat = " ".join(cls.guide.split())
        cls.readme = README.read_text(encoding="utf-8")

    def test_readme_links_the_demo_from_primary_navigation(self):
        self.assertIn("[Five-minute portfolio demo](docs/DEMO.md)", self.readme)

    def test_timeboxed_journey_uses_supported_commands_and_real_fixtures(self):
        required = (
            "## Outcome",
            "## Five-minute walkthrough",
            'CHIMERA_DEMO_ROOT="$(mktemp -d)"',
            'mkdir -p "$CHIMERA_DEMO_ROOT/runs"',
            "chimera verify-link examples/fixtures/link_margin_passed.csv",
            "--fault-plan examples/fixtures/link_fault_plan.json",
            "--output \"$CHIMERA_DEMO_ROOT/runs/synthetic-failure\" || test $? -eq 1",
            "chimera export-link",
            "chimera inspect-link",
            "chimera serve-dashboard",
            "http://127.0.0.1:8765/",
            "Press Ctrl+C",
            "Skip to run results",
        )
        for text in required:
            with self.subTest(text=text):
                self.assertIn(text, self.guide)
        self.assertLess(
            self.guide.index('mkdir -p "$CHIMERA_DEMO_ROOT/runs"'),
            self.guide.index('chimera verify-link examples/fixtures/link_margin_passed.csv'),
        )
        self.assertNotIn("0.0.0.0", self.guide)
        for relative in (
            "examples/fixtures/link_margin_passed.csv",
            "examples/fixtures/link_fault_plan.json",
        ):
            with self.subTest(relative=relative):
                self.assertTrue((ROOT / relative).is_file())

    def test_expected_results_and_boundaries_are_explicit(self):
        for text in (
            "exits 0",
            "exits 1",
            "not a crashed procedure",
            "deterministic synthetic fixtures",
            "not measured radio data or hardware",
            "read-only GET prototype",
            "no authentication",
            "not sponsor acceptance",
            "release approval",
            "deployment authorization",
            "certification",
            "penetration testing",
            "proof of vulnerability absence",
        ):
            with self.subTest(text=text):
                self.assertIn(text, self.guide_flat)


if __name__ == "__main__":
    unittest.main()
