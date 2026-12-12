import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "codeql.yml"

CHECKOUT_SHA = "fbc6f3992d24b796d5a048ff273f7fcc4a7b6c09"
CODEQL_SHA = "915412ff23e8b7659517e607487dbeae018f2934"


class CodeqlWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.workflow = WORKFLOW.read_text(encoding="utf-8")

    def test_triggers_are_bounded_and_dangerous_context_is_absent(self):
        self.assertIn("  pull_request:\n", self.workflow)
        self.assertNotIn("pull_request_target", self.workflow)
        self.assertIn("      - main\n", self.workflow)
        self.assertIn("      - magnum-opus/development\n", self.workflow)
        self.assertEqual(1, self.workflow.count('    - cron: "23 17 * * 1"'))
        self.assertNotIn("workflow_run:", self.workflow)
        self.assertNotIn("repository_dispatch:", self.workflow)

    def test_permissions_are_exact_and_credentials_are_not_persisted(self):
        permissions = (
            "permissions:\n"
            "  contents: read\n"
            "  security-events: write\n\n"
            "concurrency:"
        )
        self.assertEqual(1, self.workflow.count(permissions))
        self.assertEqual(1, self.workflow.count("permissions:"))
        self.assertNotIn("write-all", self.workflow)
        self.assertNotIn("id-token:", self.workflow)
        self.assertNotIn("${{ secrets.", self.workflow)
        self.assertEqual(1, self.workflow.count("persist-credentials: false"))

    def test_actions_are_exactly_pinned_to_reviewed_releases(self):
        expected = [
            f"actions/checkout@{CHECKOUT_SHA} # v5.1.0",
            f"github/codeql-action/init@{CODEQL_SHA} # v4.39.5",
            f"github/codeql-action/analyze@{CODEQL_SHA} # v4.39.5",
        ]
        uses = re.findall(r"(?m)^\s*uses:\s*(.+)$", self.workflow)
        self.assertEqual(expected, uses)
        for action in uses:
            self.assertRegex(action, r"^[^@]+@[0-9a-f]{40} # v\d+\.\d+\.\d+$")

    def test_analysis_is_python_only_and_operationally_bounded(self):
        self.assertEqual(1, self.workflow.count("languages: python"))
        self.assertEqual(1, self.workflow.count("queries: security-extended"))
        self.assertEqual(1, self.workflow.count("runs-on: ubuntu-24.04"))
        self.assertEqual(1, self.workflow.count("timeout-minutes: 15"))
        self.assertEqual(1, self.workflow.count("cancel-in-progress: true"))
        self.assertIn("group: codeql-${{ github.workflow }}-${{ github.ref }}", self.workflow)

    def test_workflow_has_no_release_deployment_or_artifact_scope(self):
        lowered = self.workflow.lower()
        for prohibited in (
            "upload-artifact",
            "download-artifact",
            "deployment",
            "release",
            "packages:",
            "environment:",
            "workflow_dispatch:",
        ):
            self.assertNotIn(prohibited, lowered)


if __name__ == "__main__":
    unittest.main()
