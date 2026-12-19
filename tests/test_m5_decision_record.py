"""Adversarial tests for the fail-closed M5 sponsor decision record."""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from examples import m5_decision_record as record


ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "docs" / "m5-decision-record-v1.json"
SESSION = ROOT / "docs" / "reviews" / "2026-12-09-m5-acceptance-session.md"


def completed_record() -> dict:
    value = record.pending_record()
    value["candidate"] = {
        "choice": "retained_v4",
        "commit_sha": record.RETAINED_V4_SHA,
        "nomination_reference": record.RETAINED_V4_NOMINATION,
    }
    value["review"] = {
        "participants": ["Synthetic test reviewer"],
        "observed_at": "2026-12-09T18:00:00+08:00",
        "method": "synthetic unit-test fixture",
        "environment": "test-only environment",
        "verbatim_response": "Synthetic acceptance used only to test validation.",
    }
    value["observations"] = {
        "operator_walkthrough": "performed_pass",
        "manual_device": "performed_pass",
        "screen_reader": "performed_pass",
    }
    for scenario_id, scenario in value["scenarios"].items():
        scenario.update({
            "status": "passed",
            "evidence": f"test-only/{scenario_id}.json",
            "sha256": "a" * 64,
        })
    value["decisions"].update({
        "d004": "approve",
        "d005": "approve",
        "d006": "approve",
        "p3": "approve",
        "p4": "approve",
        "p5": "approve",
        "residual_risk": "accepted",
        "m4": "approve",
        "m5": "accept",
    })
    return value


class M5DecisionRecordTests(unittest.TestCase):
    def test_committed_baseline_is_canonical_pending_and_unperformed(self):
        loaded = record.load_record(BASELINE)
        self.assertEqual(record.pending_record(), loaded)
        self.assertEqual(record.canonical_bytes(loaded), BASELINE.read_bytes())
        self.assertEqual("pending", record.record_state(loaded))
        self.assertTrue(all(
            scenario["status"] == "not_performed"
            for scenario in loaded["scenarios"].values()
        ))

    def test_prepare_is_private_non_overwriting_and_cli_inspects(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "decision.json"
            prepared = record.prepare_record(output)
            self.assertEqual(record.pending_record(), prepared)
            self.assertEqual(record.canonical_bytes(prepared), output.read_bytes())
            if os.name != "nt":
                self.assertEqual(0o600, output.stat().st_mode & 0o777)
            with self.assertRaises(record.DecisionRecordError):
                record.prepare_record(output)
            result = subprocess.run(
                [sys.executable, "-m", "examples.m5_decision_record", "inspect", str(output)],
                cwd=ROOT, text=True, capture_output=True, check=False,
            )
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertIn("state: pending", result.stdout)
            self.assertIn("authorship, trusted time and authority are not proven", result.stdout)

    @unittest.skipIf(not hasattr(os, "symlink"), "symbolic links unavailable")
    def test_prepare_and_inspect_refuse_symbolic_links(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "target.json"
            target.write_bytes(record.canonical_bytes(record.pending_record()))
            link = root / "link.json"
            link.symlink_to(target)
            with self.assertRaises(record.DecisionRecordError):
                record.prepare_record(link)
            with self.assertRaises(record.DecisionRecordError):
                record.load_record(link)

    def test_schema_is_exact_and_rejects_coercion(self):
        for mutation in ("extra", "missing", "bool-version"):
            value = record.pending_record()
            if mutation == "extra":
                value["approved"] = True
            elif mutation == "missing":
                del value["review"]
            else:
                value["schema_version"] = True
            with self.subTest(mutation=mutation), self.assertRaises(record.DecisionRecordError):
                record.validate_record(value)

    def test_loader_rejects_duplicate_fields_and_oversize(self):
        with tempfile.TemporaryDirectory() as directory:
            duplicate = Path(directory) / "duplicate.json"
            duplicate.write_text('{"schema_version":1,"schema_version":1}', encoding="utf-8")
            with self.assertRaises(record.DecisionRecordError):
                record.load_record(duplicate)
            oversized = Path(directory) / "oversized.json"
            oversized.write_bytes(b" " * (record.MAX_RECORD_BYTES + 1))
            with self.assertRaises(record.DecisionRecordError):
                record.load_record(oversized)

    def test_candidate_choices_are_exactly_bound(self):
        retained = record.pending_record()
        retained["candidate"] = {
            "choice": "retained_v4",
            "commit_sha": record.RETAINED_V4_SHA,
            "nomination_reference": record.RETAINED_V4_NOMINATION,
        }
        retained["review"] = completed_record()["review"]
        record.validate_record(retained)

        wrong = deepcopy(retained)
        wrong["candidate"]["commit_sha"] = "0" * 40
        with self.assertRaises(record.DecisionRecordError):
            record.validate_record(wrong)

        successor = record.pending_record()
        successor["candidate"] = {
            "choice": "superseding",
            "commit_sha": "1" * 40,
            "nomination_reference": "docs/future-nomination.json",
        }
        successor["review"] = completed_record()["review"]
        record.validate_record(successor)
        successor["candidate"]["commit_sha"] = record.RETAINED_V4_SHA
        with self.assertRaises(record.DecisionRecordError):
            record.validate_record(successor)

    def test_candidate_choice_itself_requires_review_context(self):
        value = record.pending_record()
        value["candidate"] = {
            "choice": "retained_v4",
            "commit_sha": record.RETAINED_V4_SHA,
            "nomination_reference": record.RETAINED_V4_NOMINATION,
        }
        with self.assertRaises(record.DecisionRecordError):
            record.validate_record(value)
        value["review"] = completed_record()["review"]
        record.validate_record(value)

    def test_pending_or_deferred_candidate_cannot_carry_performed_work(self):
        pending = record.pending_record()
        pending["review"] = completed_record()["review"]
        pending["observations"]["operator_walkthrough"] = "performed_pass"
        with self.assertRaises(record.DecisionRecordError):
            record.validate_record(pending)

        deferred = record.pending_record()
        deferred["candidate"]["choice"] = "defer"
        deferred["review"] = completed_record()["review"]
        deferred["decisions"]["m4"] = "approve"
        with self.assertRaises(record.DecisionRecordError):
            record.validate_record(deferred)

    def test_activity_requires_complete_review_identity(self):
        value = record.pending_record()
        value["candidate"]["choice"] = "defer"
        value["decisions"]["m5"] = "defer"
        with self.assertRaises(record.DecisionRecordError):
            record.validate_record(value)
        value["review"] = completed_record()["review"]
        record.validate_record(value)
        self.assertEqual("deferred", record.record_state(value))

    def test_timestamps_require_explicit_offset(self):
        value = completed_record()
        for timestamp in ("2026-12-09T18:00:00", "not-a-time", ""):
            changed = deepcopy(value)
            changed["review"]["observed_at"] = timestamp
            with self.subTest(timestamp=timestamp), self.assertRaises(record.DecisionRecordError):
                record.validate_record(changed)

    def test_performed_scenario_requires_evidence_and_digest(self):
        for field, invalid in (("evidence", None), ("sha256", None), ("sha256", "abc")):
            value = completed_record()
            value["scenarios"]["passing_workflow"][field] = invalid
            with self.subTest(field=field, invalid=invalid), self.assertRaises(
                record.DecisionRecordError
            ):
                record.validate_record(value)

    def test_performed_evidence_references_are_portable_unique_relative_paths(self):
        invalid_references = (
            "/absolute.json", "../escape.json", "nested/../escape.json",
            "nested/./result.json", "nested//result.json", "nested\\result.json",
            "result.json/", "x" * (record.MAX_EVIDENCE_REFERENCE_LENGTH + 1),
        )
        for reference in invalid_references:
            value = completed_record()
            value["scenarios"]["passing_workflow"]["evidence"] = reference
            with self.subTest(reference=reference), self.assertRaises(
                record.DecisionRecordError
            ):
                record.validate_record(value)
        duplicate = completed_record()
        duplicate["scenarios"]["passing_workflow"]["evidence"] = (
            duplicate["scenarios"]["clean_install"]["evidence"]
        )
        with self.assertRaises(record.DecisionRecordError):
            record.validate_record(duplicate)

    def test_verify_evidence_hashes_passed_and_failed_scenarios(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            nested = root / "scenario"
            nested.mkdir()
            passed = nested / "passed.json"
            failed = root / "failed.txt"
            passed.write_bytes(b'{"outcome":"pass"}\n')
            failed.write_bytes(b"expected controlled failure\n")
            value = record.pending_record()
            value["candidate"] = completed_record()["candidate"]
            value["review"] = completed_record()["review"]
            value["scenarios"]["passing_workflow"] = {
                "status": "passed", "evidence": "scenario/passed.json",
                "sha256": hashlib.sha256(passed.read_bytes()).hexdigest(),
            }
            value["scenarios"]["natural_failure"] = {
                "status": "failed", "evidence": "failed.txt",
                "sha256": hashlib.sha256(failed.read_bytes()).hexdigest(),
            }
            verified = record.verify_evidence_content(value, root)
            self.assertEqual(("passing_workflow", "natural_failure"), tuple(
                scenario_id for scenario_id, _, _ in verified
            ))
            self.assertEqual((19, 28), tuple(size for _, _, size in verified))
            self.assertEqual("observation_ready", record.session_stage(value))

    def test_verify_evidence_handles_none_missing_mismatch_and_oversize(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            self.assertEqual((), record.verify_evidence_content(record.pending_record(), root))
            value = record.pending_record()
            value["candidate"] = completed_record()["candidate"]
            value["review"] = completed_record()["review"]
            value["scenarios"]["passing_workflow"] = {
                "status": "passed", "evidence": "result.json", "sha256": "a" * 64,
            }
            with self.assertRaises(record.DecisionRecordError):
                record.verify_evidence_content(value, root)
            path = root / "result.json"
            path.write_bytes(b"wrong")
            with self.assertRaises(record.DecisionRecordError):
                record.verify_evidence_content(value, root)
            with patch.object(record, "MAX_EVIDENCE_BYTES", 4):
                with self.assertRaises(record.DecisionRecordError):
                    record.verify_evidence_content(value, root)
            with self.assertRaises(record.DecisionRecordError):
                record.verify_evidence_content(record.pending_record(), Path("relative"))

            first = root / "first.bin"
            second = root / "second.bin"
            first.write_bytes(b"123")
            second.write_bytes(b"456")
            aggregate = record.pending_record()
            aggregate["candidate"] = completed_record()["candidate"]
            aggregate["review"] = completed_record()["review"]
            aggregate["scenarios"]["passing_workflow"] = {
                "status": "passed", "evidence": "first.bin",
                "sha256": hashlib.sha256(b"123").hexdigest(),
            }
            aggregate["scenarios"]["natural_failure"] = {
                "status": "failed", "evidence": "second.bin",
                "sha256": hashlib.sha256(b"456").hexdigest(),
            }
            original_read = os.read
            read_calls = 0

            def count_reads(descriptor, size):
                nonlocal read_calls
                read_calls += 1
                return original_read(descriptor, size)

            with patch.object(record, "MAX_TOTAL_EVIDENCE_BYTES", 5), patch.object(
                record.os, "read", side_effect=count_reads
            ):
                with self.assertRaises(record.DecisionRecordError):
                    record.verify_evidence_content(aggregate, root)
            self.assertEqual(2, read_calls)

    @unittest.skipIf(not hasattr(os, "symlink"), "symbolic links unavailable")
    def test_verify_evidence_refuses_symbolic_root_components_and_file(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory).resolve()
            real = base / "real"
            real.mkdir()
            payload = real / "result.json"
            payload.write_bytes(b"content")
            value = record.pending_record()
            value["candidate"] = completed_record()["candidate"]
            value["review"] = completed_record()["review"]
            value["scenarios"]["passing_workflow"] = {
                "status": "passed", "evidence": "result.json",
                "sha256": hashlib.sha256(b"content").hexdigest(),
            }
            linked_root = base / "linked-root"
            linked_root.symlink_to(real, target_is_directory=True)
            with self.assertRaises(record.DecisionRecordError):
                record.verify_evidence_content(value, linked_root)
            nested_root = real / "root"
            nested_root.mkdir()
            (nested_root / "result.json").write_bytes(b"content")
            intermediate_link = base / "intermediate-link"
            intermediate_link.symlink_to(real, target_is_directory=True)
            with self.assertRaises(record.DecisionRecordError):
                record.verify_evidence_content(value, intermediate_link / "root")
            link = real / "linked.json"
            link.symlink_to(payload)
            value["scenarios"]["passing_workflow"]["evidence"] = "linked.json"
            with self.assertRaises(record.DecisionRecordError):
                record.verify_evidence_content(value, real)
            directory_link = real / "nested"
            directory_link.symlink_to(real, target_is_directory=True)
            value["scenarios"]["passing_workflow"]["evidence"] = "nested/result.json"
            with self.assertRaises(record.DecisionRecordError):
                record.verify_evidence_content(value, real)

    @unittest.skipIf(os.name == "nt", "special-file test requires POSIX")
    def test_verify_evidence_refuses_fifo_without_blocking(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            os.mkfifo(root / "evidence.pipe")
            value = record.pending_record()
            value["candidate"] = completed_record()["candidate"]
            value["review"] = completed_record()["review"]
            value["scenarios"]["passing_workflow"] = {
                "status": "passed", "evidence": "evidence.pipe", "sha256": "a" * 64,
            }
            with self.assertRaises(record.DecisionRecordError):
                record.verify_evidence_content(value, root)

    @unittest.skipIf(os.name == "nt", "replacement test requires POSIX")
    def test_verify_evidence_detects_live_path_replacement(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            path = root / "result.json"
            path.write_bytes(b"original")
            value = record.pending_record()
            value["candidate"] = completed_record()["candidate"]
            value["review"] = completed_record()["review"]
            value["scenarios"]["passing_workflow"] = {
                "status": "passed", "evidence": "result.json",
                "sha256": hashlib.sha256(b"original").hexdigest(),
            }
            original_read = os.read
            replaced = False

            def replace_after_read(descriptor, size):
                nonlocal replaced
                content = original_read(descriptor, size)
                if content and not replaced:
                    replaced = True
                    path.unlink()
                    path.write_bytes(b"replacement")
                return content

            with patch.object(record.os, "read", side_effect=replace_after_read):
                with self.assertRaises(record.DecisionRecordError):
                    record.verify_evidence_content(value, root)
            self.assertTrue(replaced)

    def test_verify_evidence_cli_reports_verified_and_not_applicable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            pending = root / "pending.json"
            pending.write_bytes(record.canonical_bytes(record.pending_record()))
            result = subprocess.run([
                sys.executable, "-m", "examples.m5_decision_record", "verify-evidence",
                str(pending), "--evidence-root", str(root),
            ], cwd=ROOT, text=True, capture_output=True, check=False)
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertIn("not-applicable (0 performed scenarios)", result.stdout)
            self.assertIn("authority are not proven", result.stdout)

    def test_unconditional_acceptance_rejects_observed_issue(self):
        value = completed_record()
        value["observations"]["screen_reader"] = "performed_issue"
        with self.assertRaises(record.DecisionRecordError):
            record.validate_record(value)
        value["decisions"]["m5"] = "accept_with_conditions"
        value["actions"] = [{
            "decision_ids": ["m5"],
            "description": "Resolve the observed screen-reader issue",
            "owner": "Test owner",
            "due_date": "2026-12-10",
            "status": "open",
        }]
        record.validate_record(value)

    def test_unconditional_acceptance_rejects_open_upstream_condition(self):
        value = completed_record()
        value["decisions"]["m4"] = "approve_with_conditions"
        value["actions"] = [{
            "decision_ids": ["m4"],
            "description": "Close the M4 condition",
            "owner": "Test owner",
            "due_date": "2026-12-10",
            "status": "open",
        }]
        with self.assertRaises(record.DecisionRecordError):
            record.validate_record(value)
        value["actions"][0]["status"] = "closed"
        record.validate_record(value)

    def test_action_due_date_must_exist_on_calendar(self):
        value = completed_record()
        value["decisions"]["m5"] = "accept_with_conditions"
        value["actions"] = [{
            "decision_ids": ["m5"],
            "description": "Invalid date regression",
            "owner": "Test owner",
            "due_date": "2026-99-99",
            "status": "open",
        }]
        with self.assertRaises(record.DecisionRecordError):
            record.validate_record(value)

    def test_acceptance_rejects_every_incomplete_gate(self):
        cases = {
            "m4 deferred": ("decisions", "m4", "defer"),
            "phase pending": ("decisions", "p4", "pending"),
            "risk pending": ("decisions", "residual_risk", "pending"),
            "observation absent": ("observations", "manual_device", "not_performed"),
        }
        for label, (section, field, invalid) in cases.items():
            value = completed_record()
            value[section][field] = invalid
            with self.subTest(label=label), self.assertRaises(record.DecisionRecordError):
                record.validate_record(value)

        value = completed_record()
        value["scenarios"]["recovery_reopen"].update({
            "status": "not_performed", "evidence": None, "sha256": None,
        })
        with self.assertRaises(record.DecisionRecordError):
            record.validate_record(value)

    def test_m4_approval_rejects_pending_phase_risk_and_observations(self):
        value = record.pending_record()
        value["candidate"] = completed_record()["candidate"]
        value["review"] = completed_record()["review"]
        value["decisions"]["m4"] = "approve"
        with self.assertRaises(record.DecisionRecordError):
            record.validate_record(value)

        complete = completed_record()
        complete["decisions"]["m5"] = "pending"
        for scenario in complete["scenarios"].values():
            scenario.update({"status": "not_performed", "evidence": None, "sha256": None})
        record.validate_record(complete)

    def test_conditional_m4_allows_observed_issue_with_owned_action(self):
        value = completed_record()
        value["decisions"]["m4"] = "approve_with_conditions"
        value["decisions"]["m5"] = "pending"
        value["observations"]["manual_device"] = "performed_issue"
        for scenario in value["scenarios"].values():
            scenario.update({"status": "not_performed", "evidence": None, "sha256": None})
        value["actions"] = [{
            "decision_ids": ["m4"],
            "description": "Resolve the M4 observation",
            "owner": "Test owner",
            "due_date": "2026-12-10",
            "status": "open",
        }]
        record.validate_record(value)

    def test_conditional_decision_requires_owned_action(self):
        value = completed_record()
        value["decisions"]["m5"] = "accept_with_conditions"
        with self.assertRaises(record.DecisionRecordError):
            record.validate_record(value)
        value["actions"].append({
            "decision_ids": ["m5"],
            "description": "Resolve the synthetic condition",
            "owner": "Test owner",
            "due_date": "2026-12-10",
            "status": "open",
        })
        record.validate_record(value)
        self.assertEqual("accepted_with_conditions", record.record_state(value))

    def test_every_conditional_decision_requires_explicit_action_binding(self):
        value = completed_record()
        value["decisions"].update({
            "p3": "approve_with_conditions",
            "residual_risk": "accepted_with_conditions",
            "m4": "approve_with_conditions",
            "m5": "accept_with_conditions",
        })
        value["actions"] = [{
            "decision_ids": ["m5"],
            "description": "Resolve only the M5 condition",
            "owner": "Test owner",
            "due_date": "2026-12-12",
            "status": "open",
        }]
        with self.assertRaises(record.DecisionRecordError):
            record.validate_record(value)
        value["actions"][0]["decision_ids"] = ["p3", "residual_risk", "m4", "m5"]
        record.validate_record(value)

    def test_action_binding_rejects_unknown_duplicate_and_empty_ids(self):
        for decision_ids in ([], ["unknown"], ["m5", "m5"], [["m5"]], [{"m5": True}]):
            value = completed_record()
            value["decisions"]["m5"] = "accept_with_conditions"
            value["actions"] = [{
                "decision_ids": decision_ids,
                "description": "Invalid binding regression",
                "owner": "Test owner",
                "due_date": "2026-12-12",
                "status": "open",
            }]
            with self.subTest(decision_ids=decision_ids), self.assertRaises(
                record.DecisionRecordError
            ):
                record.validate_record(value)

    def test_session_stages_are_fail_closed_and_ordered(self):
        selected = record.pending_record()
        selected["candidate"] = completed_record()["candidate"]
        selected["review"] = completed_record()["review"]
        self.assertEqual("observation_ready", record.session_stage(selected))

        approved = completed_record()
        approved["decisions"]["m5"] = "pending"
        for scenario in approved["scenarios"].values():
            scenario.update({"status": "not_performed", "evidence": None, "sha256": None})
        self.assertEqual("m5_scenario_ready", record.session_stage(approved))

        ready = completed_record()
        ready["decisions"]["m5"] = "pending"
        self.assertEqual("m5_disposition_ready", record.session_stage(ready))
        self.assertEqual("disposition_recorded", record.session_stage(completed_record()))

        blocked = deepcopy(selected)
        blocked["decisions"]["p4"] = "request_changes"
        self.assertEqual("blocked_by_prerequisite", record.session_stage(blocked))

    @unittest.skipIf(os.name == "nt", "two-root preflight requires POSIX checkout semantics")
    def test_two_root_preflight_binds_clean_control_candidate_and_external_record(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            control = root / "control"
            candidate = root / "candidate"
            control.mkdir()
            candidate.mkdir()
            (control / "examples").mkdir()
            (control / "examples" / "m5_decision_record.py").write_bytes(
                Path(record.__file__).read_bytes()
            )

            def commit(repo, message):
                subprocess.run(["git", "init", "-q", str(repo)], check=True)
                subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
                subprocess.run([
                    "git", "-C", str(repo), "-c", "user.name=Test",
                    "-c", "user.email=test@example.invalid", "commit", "-qm", message,
                    "--allow-empty",
                ], check=True)
                return subprocess.run(
                    ["git", "-C", str(repo), "rev-parse", "HEAD"],
                    check=True, text=True, capture_output=True,
                ).stdout.strip()

            commit(control, "control")
            candidate_sha = commit(candidate, "candidate")
            value = record.pending_record()
            value["candidate"] = {
                "choice": "superseding",
                "commit_sha": candidate_sha,
                "nomination_reference": "test-only/nomination.json",
            }
            value["review"] = completed_record()["review"]
            decision_path = root / "decision.json"
            decision_path.write_bytes(record.canonical_bytes(value))

            loaded, stage, control_head = record.preflight_session(
                decision_path, control, candidate
            )
            self.assertEqual(candidate_sha, loaded["candidate"]["commit_sha"])
            self.assertEqual("observation_ready", stage)
            self.assertRegex(control_head, r"^[0-9a-f]{40}$")

            evidence_root = root / "evidence"
            evidence_root.mkdir()
            payload = evidence_root / "scenario.json"
            payload.write_bytes(b"performed scenario")
            value["scenarios"]["passing_workflow"] = {
                "status": "passed", "evidence": "scenario.json",
                "sha256": hashlib.sha256(payload.read_bytes()).hexdigest(),
            }
            decision_path.write_bytes(record.canonical_bytes(value))
            with self.assertRaises(record.DecisionRecordError):
                record.preflight_session(decision_path, control, candidate)
            _, stage, _ = record.preflight_session(
                decision_path, control, candidate, evidence_root
            )
            self.assertEqual("observation_ready", stage)
            inside_evidence = control / "evidence"
            inside_evidence.mkdir()
            (inside_evidence / "scenario.json").write_bytes(b"performed scenario")
            subprocess.run(["git", "-C", str(control), "add", "."], check=True)
            subprocess.run([
                "git", "-C", str(control), "-c", "user.name=Test",
                "-c", "user.email=test@example.invalid", "commit", "-qm",
                "add inside evidence",
            ], check=True)
            with self.assertRaises(record.DecisionRecordError):
                record.preflight_session(decision_path, control, candidate, inside_evidence)
            value["scenarios"]["passing_workflow"] = {
                "status": "not_performed", "evidence": None, "sha256": None,
            }
            decision_path.write_bytes(record.canonical_bytes(value))

            with self.assertRaises(record.DecisionRecordError):
                record.preflight_session(decision_path, control, control)
            linked_record = root / "linked-decision.json"
            linked_record.symlink_to(decision_path)
            with self.assertRaises(record.DecisionRecordError):
                record.preflight_session(linked_record, control, candidate)

            mismatched = deepcopy(value)
            mismatched["candidate"]["commit_sha"] = "0" * 40
            mismatch_path = root / "mismatch.json"
            mismatch_path.write_bytes(record.canonical_bytes(mismatched))
            with self.assertRaises(record.DecisionRecordError):
                record.preflight_session(mismatch_path, control, candidate)

            control_link = root / "control-link"
            control_link.symlink_to(control, target_is_directory=True)
            with self.assertRaises(record.DecisionRecordError):
                record.preflight_session(decision_path, control_link, candidate)

            original_snapshot = record._git_snapshot
            snapshot_calls = 0

            def mutate_candidate_late(root_path, label):
                nonlocal snapshot_calls
                snapshot_calls += 1
                if snapshot_calls == 4:
                    (candidate / "late-change.txt").write_text("late", encoding="utf-8")
                return original_snapshot(root_path, label)

            with patch.object(record, "_git_snapshot", side_effect=mutate_candidate_late):
                with self.assertRaises(record.DecisionRecordError):
                    record.preflight_session(decision_path, control, candidate)
            (candidate / "late-change.txt").unlink()

            inside_record = control / "decision-inside.json"
            inside_record.write_bytes(record.canonical_bytes(value))
            commit(control, "add inside record")
            with self.assertRaises(record.DecisionRecordError):
                record.preflight_session(inside_record, control, candidate)

            (control / "examples" / "m5_decision_record.py").unlink()
            commit(control, "remove control tool")
            with self.assertRaises(record.DecisionRecordError):
                record.preflight_session(decision_path, control, candidate)

            (candidate / "dirty.txt").write_text("dirty", encoding="utf-8")
            with self.assertRaises(record.DecisionRecordError):
                record.preflight_session(decision_path, control, candidate)

    @unittest.skipIf(os.name == "nt", "descriptor-relative replacement test requires POSIX")
    def test_load_detects_path_replacement_after_descriptor_read(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "decision.json"
            path.write_bytes(record.canonical_bytes(record.pending_record()))
            original = record._entry_matches
            replaced = False

            def replace_once(parent_descriptor, name, identity):
                nonlocal replaced
                if not replaced:
                    replaced = True
                    os.unlink(name, dir_fd=parent_descriptor)
                    replacement = os.open(
                        name, os.O_WRONLY | os.O_CREAT | os.O_EXCL,
                        0o600, dir_fd=parent_descriptor,
                    )
                    os.write(replacement, b"{}")
                    os.close(replacement)
                return original(parent_descriptor, name, identity)

            with patch.object(record, "_entry_matches", side_effect=replace_once):
                with self.assertRaises(record.DecisionRecordError):
                    record.load_record(path)
            self.assertTrue(replaced)

    @unittest.skipIf(os.name == "nt", "descriptor-relative replacement test requires POSIX")
    def test_prepare_detects_replacement_without_unlinking_other_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "decision.json"
            original = record._entry_matches
            replaced = False

            def replace_once(parent_descriptor, name, identity):
                nonlocal replaced
                if not replaced:
                    replaced = True
                    os.unlink(name, dir_fd=parent_descriptor)
                    replacement = os.open(
                        name, os.O_WRONLY | os.O_CREAT | os.O_EXCL,
                        0o600, dir_fd=parent_descriptor,
                    )
                    os.write(replacement, b"unrelated replacement")
                    os.close(replacement)
                return original(parent_descriptor, name, identity)

            with patch.object(record, "_entry_matches", side_effect=replace_once):
                with self.assertRaises(record.DecisionRecordError):
                    record.prepare_record(path)
            self.assertEqual(b"unrelated replacement", path.read_bytes())

    def test_complete_synthetic_record_validates_only_as_test_fixture(self):
        value = completed_record()
        validated = record.validate_record(value)
        self.assertEqual("accepted", record.record_state(validated))
        digest = record.semantic_sha256(validated)
        self.assertRegex(digest, r"[0-9a-f]{64}\Z")
        self.assertIn("Synthetic", json.dumps(validated))

    def test_validation_controls_survive_optimized_python(self):
        source = Path(record.__file__).read_text(encoding="utf-8")
        self.assertNotRegex(source, r"(?m)^\s*assert\s")
        script = (
            "from examples.m5_decision_record import pending_record, validate_record; "
            "r=pending_record(); r['approved']=True; validate_record(r)"
        )
        result = subprocess.run(
            [sys.executable, "-O", "-c", script], cwd=ROOT,
            text=True, capture_output=True, check=False,
        )
        self.assertNotEqual(0, result.returncode)
        self.assertIn("DecisionRecordError", result.stderr)


class M5AcceptanceSessionContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.session = SESSION.read_text(encoding="utf-8")

    def test_session_is_candidate_gated_and_keeps_current_state_unperformed(self):
        required = (
            record.RETAINED_V4_SHA,
            "two separate clean Git top levels",
            "session-stage: observation_ready",
            "session-stage: m5_scenario_ready",
            "session-stage: m5_disposition_ready",
            "exact `decision_ids`",
            "Current unperformed state",
            "remain pending or not performed",
            "M5 reached its December 12 baseline",
        )
        for value in required:
            self.assertIn(value, self.session, value)
        for forbidden in (
            "M4 approved by Leo", "M5 accepted", "release authorized", "tag created",
            "git switch --detach",
        ):
            self.assertNotIn(forbidden, self.session)
        self.assertIsNone(re.search(r"-\s*\[[xX]\]", self.session))

    def test_every_machine_scenario_has_one_session_row(self):
        for scenario_id in record.SCENARIO_IDS:
            self.assertEqual(1, self.session.count(f"`{scenario_id}`"), scenario_id)

    def test_commands_and_relative_links_are_real(self):
        for command in (
            "python -m examples.m5_decision_record prepare",
            "python -m examples.m5_decision_record inspect",
            "python -m examples.m5_decision_record preflight",
            "python -m examples.m5_decision_record verify-evidence",
            '--evidence-root "$EVIDENCE_ROOT"',
            "python -m unittest discover -s tests -q",
            "scripts/verify_clean_install.sh",
            "python -m examples.operator_acceptance_prep",
            "python -m chimera.cli serve-dashboard",
        ):
            self.assertIn(command, self.session, command)
        for target in re.findall(r"\[[^]]+\]\(([^)]+)\)", self.session):
            if target.startswith(("https://", "#")):
                continue
            target_path = target.split("#", 1)[0]
            self.assertTrue((SESSION.parent / target_path).resolve().is_file(), target)

    def test_primary_guides_link_the_session_and_record(self):
        expected = {
            ROOT / "README.md": "docs/reviews/2026-12-09-m5-acceptance-session.md",
            ROOT / "docs" / "APPROVALS.md": "reviews/2026-12-09-m5-acceptance-session.md",
            ROOT / "docs" / "MANUAL.md": "reviews/2026-12-09-m5-acceptance-session.md",
            ROOT / "docs" / "PROGRAM.md": "reviews/2026-12-09-m5-acceptance-session.md",
            ROOT / "docs" / "reviews" / "2026-12-08-m5-executive-decision-brief.md":
                "2026-12-09-m5-acceptance-session.md",
        }
        for path, link in expected.items():
            self.assertIn(link, path.read_text(encoding="utf-8"), str(path))


if __name__ == "__main__":
    unittest.main()
