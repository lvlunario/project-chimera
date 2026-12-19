import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from chimera import run_with_evidence
from chimera.workflow import MAX_WORKFLOW_BYTES, WorkflowError, load_workflow, parse_workflow


class WorkflowTests(unittest.TestCase):
    def test_valid_workflow_is_deterministic_and_bounded(self):
        tasks = parse_workflow(json.dumps({
            "schema_version": 1,
            "tasks": [
                {"id": "b", "operation": "emit", "value": [1, {"ok": True}]},
                {"id": "a", "operation": "fail", "message": "expected"},
                {"id": "c", "operation": "emit", "value": None, "dependencies": ["a"]},
            ],
        }))
        records = run_with_evidence(tasks).to_dict()["tasks"]
        self.assertEqual([record["task_id"] for record in records], ["a", "b", "c"])
        self.assertEqual([record["status"] for record in records], ["failed", "succeeded", "blocked"])

    def test_rejects_invalid_documents(self):
        invalid = [
            '{"schema_version":1,"schema_version":1,"tasks":[]}',
            '{"schema_version":NaN,"tasks":[]}',
            json.dumps({"schema_version": True, "tasks": []}),
            json.dumps({"schema_version": 2, "tasks": []}),
            json.dumps({"schema_version": 1, "tasks": [], "extra": 1}),
            json.dumps({"schema_version": 1, "tasks": "no"}),
            "not json",
        ]
        for document in invalid:
            with self.subTest(document=document), self.assertRaises(WorkflowError):
                parse_workflow(document)

    def test_rejects_invalid_tasks(self):
        invalid_tasks = [
            {"id": "bad id", "operation": "emit", "value": 1},
            {"id": "a" * 129, "operation": "emit", "value": 1},
            {"id": "a", "operation": "unknown", "value": 1},
            {"id": "a", "operation": "emit"},
            {"id": "a", "operation": "emit", "value": 1, "extra": True},
            {"id": "a", "operation": "fail", "message": ""},
            {"id": "a", "operation": "fail", "message": "x" * 1001},
            {"id": "a", "operation": "fail", "message": "x", "value": 1},
            {"id": "a", "operation": "emit", "value": 1, "dependencies": "b"},
            {"id": "a", "operation": "emit", "value": 1, "dependencies": ["b", "b"]},
        ]
        for task in invalid_tasks:
            with self.subTest(task=task), self.assertRaises(WorkflowError):
                parse_workflow(json.dumps({"schema_version": 1, "tasks": [task]}))

    def test_rejects_duplicate_task_ids(self):
        document = {"schema_version": 1, "tasks": [
            {"id": "same", "operation": "emit", "value": 1},
            {"id": "same", "operation": "emit", "value": 2},
        ]}
        with self.assertRaisesRegex(WorkflowError, "Duplicate task id"):
            parse_workflow(json.dumps(document))

    def test_load_rejects_oversize_and_non_utf8(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, "workflow.json")
            path.write_bytes(b" " * (MAX_WORKFLOW_BYTES + 1))
            with self.assertRaisesRegex(WorkflowError, "exceeds"):
                load_workflow(path)
            path.write_bytes(b"\xff")
            with self.assertRaisesRegex(WorkflowError, "UTF-8"):
                load_workflow(path)

    def test_load_rejects_nonregular_and_preserves_regular_symlinks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaisesRegex(WorkflowError, "must be a regular file"):
                load_workflow(root)
            null_device = Path("/dev/null")
            if null_device.exists():
                with self.assertRaisesRegex(WorkflowError, "must be a regular file"):
                    load_workflow(null_device)
            target = root / "workflow.json"
            target.write_text(
                '{"schema_version":1,"tasks":[]}', encoding="utf-8"
            )
            link = root / "workflow-link.json"
            try:
                link.symlink_to(target)
            except (NotImplementedError, OSError):
                pass
            else:
                self.assertEqual(load_workflow(target), load_workflow(link))

    @unittest.skipUnless(hasattr(os, "mkfifo"), "FIFOs unavailable")
    def test_load_fifo_fails_without_blocking(self):
        with tempfile.TemporaryDirectory() as directory:
            fifo = Path(directory, "workflow.fifo")
            os.mkfifo(fifo)
            script = (
                "from chimera.workflow import WorkflowError, load_workflow\n"
                "try:\n"
                f"    load_workflow({str(fifo)!r})\n"
                "except WorkflowError as exc:\n"
                "    raise SystemExit(0 if str(exc) == "
                "'Workflow must be a regular file' else 2)\n"
                "raise SystemExit(3)\n"
            )
            command = [sys.executable]
            if sys.flags.optimize:
                command.append("-O")
            completed = subprocess.run(
                [*command, "-c", script], capture_output=True, text=True,
                timeout=5,
            )
            self.assertEqual(0, completed.returncode, completed.stderr)


if __name__ == "__main__":
    unittest.main()
