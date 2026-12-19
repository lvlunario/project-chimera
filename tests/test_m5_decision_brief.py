"""Keep the current M5 sponsor decision surface truthful and executable."""
from __future__ import annotations

import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
BRIEF = ROOT / "docs" / "reviews" / "2026-12-08-m5-executive-decision-brief.md"
README = ROOT / "README.md"
NOMINATION = ROOT / "docs" / "m4-candidate-nomination-v4.json"
PROGRAM_EVIDENCE = ROOT / "docs" / "m5-program-head-evidence-v1.json"
PROGRAM_HEAD = "39e59ccb6d5798ed8e1a3ca83bbf707407bad490"


class M5ExecutiveDecisionBriefTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.brief = BRIEF.read_text(encoding="utf-8")
        cls.nomination = json.loads(NOMINATION.read_text(encoding="utf-8"))
        cls.program_evidence = json.loads(PROGRAM_EVIDENCE.read_text(encoding="utf-8"))

    def test_exact_candidate_and_program_head_are_distinct_and_unambiguous(self):
        candidate = self.nomination["candidate_commit_sha"]
        self.assertNotEqual(candidate, PROGRAM_HEAD)
        self.assertEqual(1, self.brief.count(candidate))
        self.assertEqual(1, self.brief.count(PROGRAM_HEAD))
        self.assertIn("**Not nominated**", self.brief)
        self.assertIn("not included in retained v4", self.brief)

        evidence = self.program_evidence
        self.assertEqual(1, evidence["schema_version"])
        self.assertEqual(candidate, evidence["retained_candidate_sha"])
        self.assertEqual(PROGRAM_HEAD, evidence["program_head_sha"])
        self.assertEqual("ahead", evidence["comparison"]["status"])
        self.assertGreater(evidence["comparison"]["ahead_by"], 0)
        self.assertEqual(0, evidence["comparison"]["behind_by"])
        self.assertEqual(candidate, evidence["comparison"]["merge_base_sha"])

    def test_required_assets_commands_and_current_runs_are_linked(self):
        required = (
            "../DEMO.md",
            "../m4-candidate-nomination-v4.json",
            "../m5-program-head-evidence-v1.json",
            "../evidence/chimera-m4-review-b6b6878.zip",
            "2026-11-27-m4-disposition-readiness.md",
            "2026-11-28-m4-gate-disposition.md",
            "2026-11-29-m5-recovery-plan.md",
            "2026-12-02-codeql-alert-triage.md",
            "../APPROVALS.md",
            "python -B -m examples.release_review_archive inspect",
            "--extract-packet-to /tmp/chimera-m4-v4-packet",
            "47804564767",
            "47804574436",
            "47804564764",
            "47804574538",
        )
        for value in required:
            self.assertIn(value, self.brief, value)

        expected_runs = {
            ("push", "test", 47804564767),
            ("pull_request", "test", 47804574436),
            ("push", "CodeQL", 47804564764),
            ("pull_request", "CodeQL", 47804574538),
        }
        observed_runs = set()
        for run in self.program_evidence["workflow_runs"]:
            self.assertEqual("completed", run["status"])
            self.assertEqual("success", run["conclusion"])
            self.assertEqual(PROGRAM_HEAD, run["tested_sha"])
            observed_runs.add((run["event"], run["workflow"], run["run_id"]))
        self.assertEqual(expected_runs, observed_runs)

        for target in re.findall(r"\[[^]]+\]\(([^)]+)\)", self.brief):
            if target.startswith(("https://", "#")):
                continue
            resolved = (BRIEF.parent / target).resolve()
            self.assertTrue(resolved.is_file(), target)

    def test_every_human_decision_remains_pending_or_unperformed(self):
        pending = (
            "Reviewer/participants: pending",
            "Observation date (Asia/Manila): pending",
            "Method/environment: pending",
            "Candidate choice: pending",
            "D-004 response: pending",
            "D-005 response: pending",
            "D-006 response: pending",
            "P3 decision: pending",
            "P4 decision: pending",
            "P5 decision: pending",
            "Residual-risk disposition: pending",
            "M4 decision: pending",
            "M5 decision: pending",
            "Conditions/actions/owners/dates: pending",
            "Verbatim sponsor response: pending",
        )
        for value in pending:
            self.assertEqual(1, self.brief.count(value), value)
        for value in (
            "Operator walkthrough: NOT PERFORMED",
            "Manual device observation: NOT PERFORMED",
            "Screen-reader observation: NOT PERFORMED",
        ):
            self.assertEqual(1, self.brief.count(value), value)
        self.assertIsNone(re.search(r"-\s*\[[xX]\]", self.brief))
        sponsor_record = self.brief.split("## Sponsor decision record", 1)[1].split(
            "## Available choices", 1
        )[0]
        self.assertIsNone(
            re.search(
                r"\b(?:approval|acceptance) granted\b|\bM[45]\s+(?:approved|accepted)\b|"
                r"\brelease authorized\b|\btag created\b|\bdeployed\b",
                sponsor_record,
                flags=re.IGNORECASE,
            )
        )

    def test_choices_authority_boundary_and_primary_navigation_are_explicit(self):
        headings = (
            "## Executive status",
            "## Candidate versus program head",
            "## Evidence since nomination",
            "## 10–15 minute assisted session",
            "## Sponsor decision record",
            "## Available choices",
            "## Authority and non-claims",
        )
        for heading in headings:
            self.assertEqual(1, self.brief.count(heading), heading)
        for choice in (
            "### A. Review and disposition retained v4",
            "### B. Request a superseding candidate",
            "### C. Defer",
        ):
            self.assertEqual(1, self.brief.count(choice), choice)
        for boundary in (
            "cannot merge PR #1", "create a tag", "release", "deploy",
            "close integration-held issues", "infer approval", "backdate a decision",
        ):
            self.assertIn(boundary, self.brief, boundary)

        readme = README.read_text(encoding="utf-8")
        link = (
            "[M5 executive decision brief]"
            "(docs/reviews/2026-12-08-m5-executive-decision-brief.md)"
        )
        self.assertEqual(1, readme.count(link))


if __name__ == "__main__":
    unittest.main()
