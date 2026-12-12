import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "test.yml"

EXPECTED_ACTIONS = {
    "actions/checkout": (
        "fbc6f3992d24b796d5a048ff273f7fcc4a7b6c09",
        "v5.1.0",
    ),
    "actions/setup-python": (
        "ece7cb06caefa5fff74198d8649806c4678c61a1",
        "v6.3.0",
    ),
}

USES_LINE = re.compile(
    r"^\s*uses:\s*([^@\s]+)@([0-9a-f]+)\s+#\s+(v[0-9]+(?:\.[0-9]+){2})\s*$"
)


class CiWorkflowTests(unittest.TestCase):
    def test_jobs_pin_the_reviewed_runner_generation(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")

        self.assertEqual(2, workflow.count("runs-on: ubuntu-24.04"))
        self.assertNotIn("ubuntu-latest", workflow)

    def test_official_actions_use_reviewed_node24_release_pins(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")
        observed = []
        for line in workflow.splitlines():
            if "uses:" not in line:
                continue
            match = USES_LINE.fullmatch(line)
            self.assertIsNotNone(
                match,
                f"every action must use a reviewed 40-character SHA and patch tag: {line}",
            )
            action, commit, version = match.groups()
            self.assertIn(action, EXPECTED_ACTIONS)
            self.assertEqual(40, len(commit))
            self.assertEqual(EXPECTED_ACTIONS[action], (commit, version))
            observed.append(action)

        self.assertEqual(
            ["actions/checkout", "actions/setup-python"] * 2,
            observed,
        )

    def test_checkout_credentials_remain_disabled(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")
        self.assertEqual(2, workflow.count("persist-credentials: false"))

    def test_wheel_build_tools_use_exact_reviewed_versions(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")
        command = (
            "run: python -m pip install --disable-pip-version-check "
            '"packaging==26.4" "setuptools==84.2.1" "wheel==0.48.0"'
        )

        self.assertEqual(1, workflow.count(command))
        self.assertNotIn("setuptools>=", workflow)
        for package in ("packaging", "setuptools", "wheel"):
            self.assertEqual(1, workflow.count(f'"{package}=='))

    def test_supported_python_jobs_run_normal_and_optimized_regressions(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")
        normal = "run: python -m unittest discover -s tests -v"
        optimized = "run: python -O -m unittest discover -s tests -v"

        self.assertEqual(1, workflow.count(normal))
        self.assertEqual(1, workflow.count(optimized))
        self.assertLess(workflow.index(normal), workflow.index(optimized))

    def test_repeatability_gate_runs_after_regressions_and_before_clean_install(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")
        tools = "Prepare offline wheel build tools"
        optimized = "run: python -O -m unittest discover -s tests -v"
        repeatability = "run: python scripts/verify_reproducible_wheel.py"
        clean_install = "run: scripts/verify_clean_install.sh"

        for expected in (tools, optimized, repeatability, clean_install):
            self.assertEqual(1, workflow.count(expected), expected)
        self.assertLess(workflow.index(tools), workflow.index(repeatability))
        self.assertLess(workflow.index(optimized), workflow.index(repeatability))
        self.assertLess(workflow.index(repeatability), workflow.index(clean_install))
        self.assertNotIn("actions/upload-artifact", workflow)

    def test_retained_m4_packet_materialization_is_ordered_and_runner_temporary(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")
        lineage = "run: python -B -m examples.release_candidate_nomination inspect-retained"
        materialize = "python -B -m examples.release_review_archive inspect"
        archive = "docs/evidence/chimera-m4-review-b6b6878.zip"
        destination = '--extract-packet-to "$RUNNER_TEMP/chimera-m4-v4-packet"'
        clean_install = "run: scripts/verify_clean_install.sh"

        for expected in (lineage, materialize, archive, destination, clean_install):
            self.assertEqual(1, workflow.count(expected), expected)
        self.assertLess(workflow.index(lineage), workflow.index(materialize))
        self.assertLess(workflow.index(materialize), workflow.index(clean_install))


if __name__ == "__main__":
    unittest.main()
