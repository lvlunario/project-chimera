"""Prepare and inspect a fail-closed M5 sponsor decision record.

The record transports a human decision; it never creates one. A successful inspection
proves only that the supplied fields form a coherent version-1 record.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
from typing import Any


RETAINED_V4_SHA = "b6b6878a3c4fdc700683508a19b5a5bc2e178671"
RETAINED_V4_NOMINATION = "docs/m4-candidate-nomination-v4.json"
MAX_RECORD_BYTES = 64 * 1024
SHA_PATTERN = re.compile(r"[0-9a-f]{40}\Z")
DIGEST_PATTERN = re.compile(r"[0-9a-f]{64}\Z")
DATE_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}\Z")

PHASE_DECISIONS = {
    "pending", "approve", "approve_with_conditions", "request_changes", "defer",
}
M5_DECISIONS = {
    "pending", "accept", "accept_with_conditions", "request_changes", "defer",
}
RISK_DECISIONS = {
    "pending", "accepted", "accepted_with_conditions", "rejected", "defer",
}
OBSERVATION_STATES = {"not_performed", "performed_pass", "performed_issue"}
SCENARIO_STATES = {"not_performed", "passed", "failed"}
SCENARIO_IDS = (
    "clean_install",
    "passing_workflow",
    "natural_failure",
    "synthetic_failure",
    "malformed_input",
    "recovery_reopen",
    "report_agreement",
    "handoff_reinspection",
    "operator_dashboard",
)


class DecisionRecordError(ValueError):
    """The decision record is unavailable, malformed or internally inconsistent."""


def pending_record() -> dict[str, Any]:
    """Return a fresh pending version-1 record without selecting a candidate."""
    return {
        "schema_version": 1,
        "record_type": "chimera.m5-sponsor-decision",
        "candidate": {
            "choice": "pending",
            "commit_sha": None,
            "nomination_reference": None,
        },
        "review": {
            "participants": [],
            "observed_at": None,
            "method": None,
            "environment": None,
            "verbatim_response": None,
        },
        "observations": {
            "operator_walkthrough": "not_performed",
            "manual_device": "not_performed",
            "screen_reader": "not_performed",
        },
        "scenarios": {
            scenario: {"status": "not_performed", "evidence": None, "sha256": None}
            for scenario in SCENARIO_IDS
        },
        "decisions": {
            "d004": "pending",
            "d005": "pending",
            "d006": "pending",
            "p3": "pending",
            "p4": "pending",
            "p5": "pending",
            "residual_risk": "pending",
            "m4": "pending",
            "m5": "pending",
        },
        "actions": [],
    }


def _exact_object(value: Any, fields: set[str], label: str) -> dict[str, Any]:
    if type(value) is not dict:
        raise DecisionRecordError(f"{label} must be an object")
    missing = fields - set(value)
    extra = set(value) - fields
    if missing or extra:
        raise DecisionRecordError(
            f"{label} fields changed; missing={sorted(missing)}, extra={sorted(extra)}"
        )
    return value


def _enum(value: Any, allowed: set[str], label: str) -> str:
    if type(value) is not str or value not in allowed:
        raise DecisionRecordError(f"{label} is not an allowed value")
    return value


def _optional_text(value: Any, label: str) -> str | None:
    if value is None:
        return None
    if type(value) is not str or not value.strip() or value != value.strip():
        raise DecisionRecordError(f"{label} must be null or trimmed non-empty text")
    return value


def _timestamp(value: Any) -> str | None:
    text = _optional_text(value, "review.observed_at")
    if text is None:
        return None
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as exc:
        raise DecisionRecordError("review.observed_at is not an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise DecisionRecordError("review.observed_at must include a UTC offset")
    return text


def _review_complete(review: dict[str, Any]) -> bool:
    participants = review["participants"]
    if type(participants) is not list or not participants:
        return False
    if any(type(item) is not str or not item.strip() or item != item.strip()
           for item in participants):
        return False
    return all(review[field] is not None for field in (
        "observed_at", "method", "environment", "verbatim_response",
    ))


def _validate_candidate(candidate: dict[str, Any]) -> str:
    choice = _enum(
        candidate["choice"], {"pending", "retained_v4", "superseding", "defer"},
        "candidate.choice",
    )
    commit = candidate["commit_sha"]
    nomination = _optional_text(candidate["nomination_reference"],
                                "candidate.nomination_reference")
    if commit is not None and (type(commit) is not str or SHA_PATTERN.fullmatch(commit) is None):
        raise DecisionRecordError("candidate.commit_sha must be null or a lowercase full SHA")
    if choice in {"pending", "defer"}:
        if commit is not None or nomination is not None:
            raise DecisionRecordError(f"candidate {choice} cannot identify a commit")
    elif choice == "retained_v4":
        if commit != RETAINED_V4_SHA or nomination != RETAINED_V4_NOMINATION:
            raise DecisionRecordError("retained_v4 must use the retained v4 SHA and nomination")
    else:
        if commit is None or commit == RETAINED_V4_SHA or nomination is None:
            raise DecisionRecordError(
                "superseding candidate requires a distinct full SHA and nomination reference"
            )
    return choice


def _validate_scenarios(scenarios: dict[str, Any]) -> bool:
    all_passed = True
    for scenario_id in SCENARIO_IDS:
        scenario = _exact_object(
            scenarios[scenario_id], {"status", "evidence", "sha256"},
            f"scenarios.{scenario_id}",
        )
        status_value = _enum(
            scenario["status"], SCENARIO_STATES, f"scenarios.{scenario_id}.status"
        )
        evidence = _optional_text(scenario["evidence"],
                                  f"scenarios.{scenario_id}.evidence")
        digest = scenario["sha256"]
        if status_value == "not_performed":
            if evidence is not None or digest is not None:
                raise DecisionRecordError(
                    f"unperformed scenario {scenario_id} cannot claim evidence"
                )
        else:
            if evidence is None or type(digest) is not str or DIGEST_PATTERN.fullmatch(digest) is None:
                raise DecisionRecordError(
                    f"performed scenario {scenario_id} requires evidence and SHA-256"
                )
        all_passed = all_passed and status_value == "passed"
    return all_passed


def validate_record(value: Any) -> dict[str, Any]:
    """Validate and return a coherent version-1 record."""
    record = _exact_object(value, {
        "schema_version", "record_type", "candidate", "review", "observations",
        "scenarios", "decisions", "actions",
    }, "record")
    if type(record["schema_version"]) is not int or record["schema_version"] != 1:
        raise DecisionRecordError("schema_version must be integer 1")
    if record["record_type"] != "chimera.m5-sponsor-decision":
        raise DecisionRecordError("record_type changed")

    candidate = _exact_object(
        record["candidate"], {"choice", "commit_sha", "nomination_reference"}, "candidate"
    )
    choice = _validate_candidate(candidate)

    review = _exact_object(record["review"], {
        "participants", "observed_at", "method", "environment", "verbatim_response",
    }, "review")
    if type(review["participants"]) is not list or any(
        type(item) is not str or not item.strip() or item != item.strip()
        for item in review["participants"]
    ):
        raise DecisionRecordError("review.participants must be trimmed non-empty strings")
    _timestamp(review["observed_at"])
    for field in ("method", "environment", "verbatim_response"):
        _optional_text(review[field], f"review.{field}")

    observations = _exact_object(record["observations"], {
        "operator_walkthrough", "manual_device", "screen_reader",
    }, "observations")
    for field, state in observations.items():
        _enum(state, OBSERVATION_STATES, f"observations.{field}")

    scenarios = _exact_object(record["scenarios"], set(SCENARIO_IDS), "scenarios")
    all_scenarios_passed = _validate_scenarios(scenarios)

    decisions = _exact_object(record["decisions"], {
        "d004", "d005", "d006", "p3", "p4", "p5", "residual_risk", "m4", "m5",
    }, "decisions")
    for field in ("d004", "d005", "d006", "p3", "p4", "p5", "m4"):
        _enum(decisions[field], PHASE_DECISIONS, f"decisions.{field}")
    _enum(decisions["residual_risk"], RISK_DECISIONS, "decisions.residual_risk")
    m5 = _enum(decisions["m5"], M5_DECISIONS, "decisions.m5")

    actions = record["actions"]
    if type(actions) is not list:
        raise DecisionRecordError("actions must be a list")
    for index, action_value in enumerate(actions):
        action = _exact_object(action_value, {
            "description", "owner", "due_date", "status",
        }, f"actions[{index}]")
        for field in ("description", "owner"):
            if _optional_text(action[field], f"actions[{index}].{field}") is None:
                raise DecisionRecordError(f"actions[{index}].{field} is required")
        if type(action["due_date"]) is not str or DATE_PATTERN.fullmatch(action["due_date"]) is None:
            raise DecisionRecordError(f"actions[{index}].due_date must be YYYY-MM-DD")
        try:
            date.fromisoformat(action["due_date"])
        except ValueError as exc:
            raise DecisionRecordError(
                f"actions[{index}].due_date is not a calendar date"
            ) from exc
        _enum(action["status"], {"open", "closed"}, f"actions[{index}].status")

    nonpending = any(value != "pending" for value in decisions.values())
    observation_activity = any(
        value != "not_performed" for value in observations.values()
    )
    scenario_activity = any(
        scenario["status"] != "not_performed" for scenario in scenarios.values()
    )
    activity = choice != "pending" or nonpending or observation_activity or scenario_activity
    if activity and not _review_complete(review):
        raise DecisionRecordError(
            "recorded activity requires participants, timestamp, method, environment and response"
        )
    if choice == "pending" and (nonpending or observation_activity or scenario_activity):
        raise DecisionRecordError("activity cannot be recorded before candidate choice")
    if (observation_activity or scenario_activity) and choice not in {
        "retained_v4", "superseding",
    }:
        raise DecisionRecordError("performed work requires an exact selected candidate")
    if choice == "defer" and any(
        value not in {"pending", "defer"} for value in decisions.values()
    ):
        raise DecisionRecordError("deferred candidate choice permits only pending/defer states")
    if any(value.endswith("_with_conditions") for value in decisions.values()) and not actions:
        raise DecisionRecordError("conditional decisions require at least one owned action")

    m4 = decisions["m4"]
    if m4 in {"approve", "approve_with_conditions"}:
        if choice not in {"retained_v4", "superseding"}:
            raise DecisionRecordError("M4 approval requires an exact selected candidate")
        for field in ("d004", "d005", "d006", "p3", "p4", "p5"):
            if decisions[field] not in {"approve", "approve_with_conditions"}:
                raise DecisionRecordError(f"M4 approval requires {field} approval")
        if decisions["residual_risk"] not in {"accepted", "accepted_with_conditions"}:
            raise DecisionRecordError("M4 approval requires residual-risk disposition")
        if any(value == "not_performed" for value in observations.values()):
            raise DecisionRecordError("M4 approval requires every human observation")
        if m4 == "approve" and m5 == "pending":
            if any(value != "performed_pass" for value in observations.values()):
                raise DecisionRecordError(
                    "unconditional M4 approval requires passing human observations"
                )
            if any(action["status"] != "closed" for action in actions):
                raise DecisionRecordError(
                    "unconditional M4 approval cannot retain open actions"
                )
            conditional_phase = any(
                decisions[field] == "approve_with_conditions"
                for field in ("d004", "d005", "d006", "p3", "p4", "p5")
            ) or decisions["residual_risk"] == "accepted_with_conditions"
            if conditional_phase and not actions:
                raise DecisionRecordError(
                    "unconditional M4 approval must retain closed condition evidence"
                )

    if m5 in {"accept", "accept_with_conditions"}:
        if choice not in {"retained_v4", "superseding"}:
            raise DecisionRecordError("M5 acceptance requires an exact selected candidate")
        if m4 not in {"approve", "approve_with_conditions"}:
            raise DecisionRecordError("M5 acceptance requires M4 approval")
        for field in ("d004", "d005", "d006", "p3", "p4", "p5"):
            if decisions[field] not in {"approve", "approve_with_conditions"}:
                raise DecisionRecordError(f"M5 acceptance requires {field} approval")
        if decisions["residual_risk"] not in {"accepted", "accepted_with_conditions"}:
            raise DecisionRecordError("M5 acceptance requires residual-risk disposition")
        if any(value == "not_performed" for value in observations.values()):
            raise DecisionRecordError("M5 acceptance requires every human observation")
        if not all_scenarios_passed:
            raise DecisionRecordError("M5 acceptance requires every final scenario to pass")
        if m5 == "accept":
            if any(value != "performed_pass" for value in observations.values()):
                raise DecisionRecordError(
                    "unconditional M5 acceptance requires passing human observations"
                )
            if any(action["status"] != "closed" for action in actions):
                raise DecisionRecordError(
                    "unconditional M5 acceptance cannot retain open actions"
                )
            conditional_upstream = any(
                decisions[field] == "approve_with_conditions"
                for field in ("d004", "d005", "d006", "p3", "p4", "p5", "m4")
            ) or decisions["residual_risk"] == "accepted_with_conditions"
            if conditional_upstream and not actions:
                raise DecisionRecordError(
                    "unconditional M5 acceptance must retain closed condition evidence"
                )

    return record


def canonical_bytes(record: dict[str, Any]) -> bytes:
    return (json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
            + "\n").encode("utf-8")


def semantic_sha256(record: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_bytes(record)).hexdigest()


def _duplicate_safe_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DecisionRecordError(f"duplicate JSON field: {key}")
        result[key] = value
    return result


def _identity(metadata: os.stat_result) -> tuple[int, int]:
    return metadata.st_dev, metadata.st_ino


def _open_parent(path: Path) -> tuple[int, tuple[int, int]]:
    if path.name in {"", ".", ".."}:
        raise DecisionRecordError("record path must name one file")
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path.parent, flags)
        metadata = os.fstat(descriptor)
        live = os.stat(path.parent, follow_symlinks=False)
    except OSError as exc:
        if "descriptor" in locals():
            os.close(descriptor)
        raise DecisionRecordError("record parent must be an available real directory") from exc
    identity = _identity(metadata)
    if not stat.S_ISDIR(metadata.st_mode) or _identity(live) != identity:
        os.close(descriptor)
        raise DecisionRecordError("record parent changed or is not a real directory")
    return descriptor, identity


def _parent_matches(path: Path, identity: tuple[int, int]) -> bool:
    try:
        metadata = os.stat(path.parent, follow_symlinks=False)
    except OSError:
        return False
    return stat.S_ISDIR(metadata.st_mode) and _identity(metadata) == identity


def _entry_matches(parent_descriptor: int, name: str,
                   identity: tuple[int, int]) -> bool:
    try:
        metadata = os.stat(name, dir_fd=parent_descriptor, follow_symlinks=False)
    except OSError:
        return False
    return stat.S_ISREG(metadata.st_mode) and _identity(metadata) == identity


def load_record(path_value: str | Path) -> dict[str, Any]:
    path = Path(path_value)
    parent_descriptor, parent_identity = _open_parent(path)
    descriptor: int | None = None
    try:
        descriptor = os.open(
            path.name,
            os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0),
            dir_fd=parent_descriptor,
        )
        with os.fdopen(descriptor, "rb") as stream:
            descriptor = None
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode):
                raise DecisionRecordError("record must be a regular, non-symbolic file")
            identity = _identity(info)
            if info.st_size > MAX_RECORD_BYTES:
                raise DecisionRecordError("record exceeds the 64 KiB limit")
            content = stream.read(MAX_RECORD_BYTES + 1)
            # Keep the original descriptor open through the directory-entry check.
            # On POSIX, an unlinked inode cannot be reused while this reference is
            # live; closing it first made replacement detection filesystem-dependent.
            if not _entry_matches(parent_descriptor, path.name, identity) or not _parent_matches(
                path, parent_identity
            ):
                raise DecisionRecordError("record path changed while it was read")
        if len(content) > MAX_RECORD_BYTES:
            raise DecisionRecordError("record exceeds the 64 KiB limit")
    except OSError as exc:
        raise DecisionRecordError(f"record is unavailable: {path}") from exc
    finally:
        if descriptor is not None:
            os.close(descriptor)
        os.close(parent_descriptor)
    try:
        value = json.loads(content.decode("utf-8"), object_pairs_hook=_duplicate_safe_object)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise DecisionRecordError("record is not readable canonical JSON input") from exc
    return validate_record(value)


def prepare_record(path_value: str | Path) -> dict[str, Any]:
    path = Path(path_value)
    record = pending_record()
    content = canonical_bytes(record)
    parent_descriptor, parent_identity = _open_parent(path)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    descriptor: int | None = None
    identity: tuple[int, int] | None = None
    success = False
    try:
        descriptor = os.open(path.name, flags, 0o600, dir_fd=parent_descriptor)
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode):
            raise DecisionRecordError("new decision record is not a regular file")
        identity = _identity(metadata)
        with os.fdopen(os.dup(descriptor), "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.fsync(parent_descriptor)
        if not _entry_matches(parent_descriptor, path.name, identity) or not _parent_matches(
            path, parent_identity
        ):
            raise DecisionRecordError("decision record path changed during publication")
        success = True
    except OSError as exc:
        raise DecisionRecordError(f"cannot create new decision record: {path}") from exc
    finally:
        if not success and identity is not None and _entry_matches(
            parent_descriptor, path.name, identity
        ):
            try:
                os.unlink(path.name, dir_fd=parent_descriptor)
                os.fsync(parent_descriptor)
            except OSError:
                pass
        if descriptor is not None:
            os.close(descriptor)
        os.close(parent_descriptor)
    return record


def record_state(record: dict[str, Any]) -> str:
    m5 = record["decisions"]["m5"]
    if m5 == "accept":
        return "accepted"
    if m5 == "accept_with_conditions":
        return "accepted_with_conditions"
    if record["candidate"]["choice"] == "defer" or m5 == "defer":
        return "deferred"
    if any(value != "pending" for value in record["decisions"].values()):
        return "decision_recorded"
    return "pending"


def _print_result(record: dict[str, Any], path: Path) -> None:
    print(f"record: {path}")
    print(f"state: {record_state(record)}")
    print(f"candidate-choice: {record['candidate']['choice']}")
    print(f"semantic-sha256: {semantic_sha256(record)}")
    print("boundary: coherent record only; authorship, trusted time and authority are not proven")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare", help="create a new pending record")
    prepare.add_argument("output", type=Path)
    inspect = commands.add_parser("inspect", help="validate an existing record")
    inspect.add_argument("record", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "prepare":
            record = prepare_record(args.output)
            _print_result(record, args.output)
        else:
            record = load_record(args.record)
            _print_result(record, args.record)
    except DecisionRecordError as exc:
        print(f"m5-decision-record: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
