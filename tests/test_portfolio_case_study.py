"""Protect the recruiter case study's evidence and authority boundaries."""
from pathlib import Path
import re
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[1]
CASE_STUDY = ROOT / "docs" / "PORTFOLIO.md"
README = ROOT / "README.md"
PROJECT = ROOT / "pyproject.toml"


class PortfolioCaseStudyContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case_study = CASE_STUDY.read_text(encoding="utf-8")
        cls.case_study_flat = " ".join(cls.case_study.split())
        cls.case_study_lower = cls.case_study_flat.lower()
        cls.readme = README.read_text(encoding="utf-8")

    def test_readme_links_case_study_once_from_primary_navigation(self):
        link = "[Recruiter case study](docs/PORTFOLIO.md)"
        self.assertEqual(self.readme.count(link), 1)
        self.assertLess(self.readme.index(link), self.readme.index("## Progress snapshot"))

    def test_stable_story_sections_are_present_once(self):
        for heading in (
            "## Executive snapshot",
            "## Engineering problem",
            "## Product and architecture",
            "## Representative workflow",
            "## Leadership and delivery",
            "## Verified evidence",
            "## Failure investigations",
            "## Boundaries and non-claims",
            "## Five-minute demo",
            "## Interview talking points",
        ):
            with self.subTest(heading=heading):
                self.assertEqual(self.case_study.count(heading), 1)

    def test_all_local_links_resolve_to_regular_files(self):
        links = re.findall(r"\[[^]]+\]\(([^)]+)\)", self.case_study)
        self.assertTrue(links)
        for target in links:
            if target.startswith(("https://", "http://", "#")):
                continue
            path = (CASE_STUDY.parent / target.split("#", 1)[0]).resolve()
            with self.subTest(target=target):
                self.assertTrue(path.is_relative_to(ROOT))
                self.assertTrue(path.is_file())

    def test_durable_evidence_sources_are_linked(self):
        for target in (
            "DEMO.md",
            "ARCHITECTURE.md",
            "REQUIREMENTS.md",
            "QUALITY.md",
            "PROGRAM.md",
            "ROADMAP.md",
            "daily/2026-12-14.md",
            "threat-model-v1.json",
            "m4-candidate-nomination-v4.json",
            "reviews/2026-12-08-m5-executive-decision-brief.md",
        ):
            with self.subTest(target=target):
                self.assertIn(f"]({target})", self.case_study)

    def test_dated_metrics_and_metadata_claims_are_scoped(self):
        project = tomllib.loads(PROJECT.read_text(encoding="utf-8"))["project"]
        self.assertEqual(project["dependencies"], [])
        self.assertEqual(set(project["scripts"]), {"chimera", "chimera-demo"})
        for text in (
            "At the December 14 program head",
            "421/421 tests normally",
            "421/421 under optimized Python",
            "139 requirements across 23 groups",
            "earlier **136-requirement** inventory",
            "zero runtime dependencies",
            "two console commands",
            "same-host-interpreter, pinned-toolchain context",
        ):
            with self.subTest(text=text):
                self.assertIn(text, self.case_study)

    def test_authority_and_security_boundaries_are_explicit(self):
        for text in (
            "pre-alpha engineering prototype",
            "deterministic synthetic fixtures",
            "not measured radio data or hardware",
            "local read-only prototype",
            "trusted local host",
            "no authentication",
            "proof of vulnerability absence",
            "penetration testing or security certification",
            "M4/M5 remain pending",
            "not sponsor acceptance",
            "release approval",
            "deployment authorization",
            "AI-assisted, cross-functional product-development program",
            "does not imply a staffed human organization",
        ):
            with self.subTest(text=text):
                self.assertIn(text.lower(), self.case_study_lower)

    def test_unambiguous_overclaims_are_absent(self):
        for phrase in (
            "has been deployed to production",
            "m4 approved",
            "m5 accepted",
            "security certified",
            "production customer data",
            "managed a team of 100",
            "led a 100-developer team",
        ):
            with self.subTest(phrase=phrase):
                self.assertNotIn(phrase, self.case_study_lower)


if __name__ == "__main__":
    unittest.main()
