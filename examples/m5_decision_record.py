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
import subprocess
import sys
from typing import Any


RETAINED_V4_SHA = "b6b6878a3c4fdc700683508a19b5a5bc2e178671"
RETAINED_V4_NOMINATION = "docs/m4-candidate-nomination-v4.json"
MAX_RECORD_BYTES = 64 * 1024
MAX_EVIDENCE_BYTES = 16 * 1024 * 1024
MAX_TOTAL_EVIDENCE_BYTES = 64 * 1024 * 1024
MAX_EVIDENCE_REFERENCE_LENGTH = 512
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
DECISION_IDS = (
    "d004", "d005", "d006", "p3", "p4", "p5", "residual_risk", "m4", "m5",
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
    references: set[str] = set()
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
            _evidence_parts(evidence, f"scenarios.{scenario_id}.evidence")
            if evidence in references:
                raise DecisionRecordError("performed scenarios require unique evidence references")
            references.add(evidence)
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
            "decision_ids", "description", "owner", "due_date", "status",
        }, f"actions[{index}]")
        decision_ids = action["decision_ids"]
        if type(decision_ids) is not list or not decision_ids:
            raise DecisionRecordError(f"actions[{index}].decision_ids must be a non-empty list")
        if any(type(item) is not str or item not in DECISION_IDS for item in decision_ids):
            raise DecisionRecordError(
                f"actions[{index}].decision_ids must be unique decision identifiers"
            )
        if len(decision_ids) != len(set(decision_ids)):
            raise DecisionRecordError(
                f"actions[{index}].decision_ids must be unique decision identifiers"
            )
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
    conditional_decisions = {
        field for field, value in decisions.items() if value.endswith("_with_conditions")
    }
    covered_decisions = {
        decision_id for action in actions for decision_id in action["decision_ids"]
    }
    uncovered = conditional_decisions - covered_decisions
    if uncovered:
        raise DecisionRecordError(
            f"conditional decisions require bound owned actions: {sorted(uncovered)}"
        )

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


def _open_root(path_value: str | Path, label: str) -> tuple[Path, int, tuple[int, int]]:
    path = Path(path_value)
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
        metadata = os.fstat(descriptor)
        live = os.stat(path, follow_symlinks=False)
    except OSError as exc:
        if "descriptor" in locals():
            os.close(descriptor)
        raise DecisionRecordError(f"{label} must be an available real directory") from exc
    identity = _identity(metadata)
    if not stat.S_ISDIR(metadata.st_mode) or _identity(live) != identity:
        os.close(descriptor)
        raise DecisionRecordError(f"{label} changed or is not a real directory")
    return path.resolve(), descriptor, identity


def _root_matches(path: Path, descriptor: int, identity: tuple[int, int]) -> bool:
    try:
        opened = os.fstat(descriptor)
        live = os.stat(path, follow_symlinks=False)
    except OSError:
        return False
    return (
        stat.S_ISDIR(opened.st_mode)
        and stat.S_ISDIR(live.st_mode)
        and _identity(opened) == identity
        and _identity(live) == identity
    )


def _evidence_parts(reference: str, label: str = "evidence reference") -> tuple[str, ...]:
    if (
        type(reference) is not str
        or not reference
        or len(reference) > MAX_EVIDENCE_REFERENCE_LENGTH
        or "\\" in reference
        or "\x00" in reference
        or reference.startswith("/")
    ):
        raise DecisionRecordError(f"{label} must be a bounded relative POSIX path")
    parts = tuple(reference.split("/"))
    if any(part in {"", ".", ".."} for part in parts):
        raise DecisionRecordError(f"{label} must be a normalized relative POSIX path")
    return parts


def _stable_file_metadata(metadata: os.stat_result) -> tuple[int, ...]:
    return (
        metadata.st_dev, metadata.st_ino, metadata.st_mode, metadata.st_size,
        metadata.st_mtime_ns, metadata.st_ctime_ns,
    )


def _open_evidence_root(path: Path) -> tuple[
    int, tuple[int, int], list[int], list[tuple[int, str, int, tuple[int, int]]]
]:
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    descriptors: list[int] = []
    chain: list[tuple[int, str, int, tuple[int, int]]] = []
    try:
        parent = os.open(os.path.sep, flags)
        descriptors.append(parent)
        for component in path.parts[1:]:
            descriptor = os.open(component, flags, dir_fd=parent)
            descriptors.append(descriptor)
            metadata = os.fstat(descriptor)
            live = os.stat(component, dir_fd=parent, follow_symlinks=False)
            identity = _identity(metadata)
            if (
                not stat.S_ISDIR(metadata.st_mode)
                or not stat.S_ISDIR(live.st_mode)
                or _identity(live) != identity
            ):
                raise DecisionRecordError(
                    "evidence root contains a changed or symbolic component"
                )
            chain.append((parent, component, descriptor, identity))
            parent = descriptor
        metadata = os.fstat(parent)
        identity = _identity(metadata)
        if not stat.S_ISDIR(metadata.st_mode):
            raise DecisionRecordError("evidence root is not a real directory")
        return parent, identity, descriptors, chain
    except OSError as exc:
        for descriptor in reversed(descriptors):
            os.close(descriptor)
        raise DecisionRecordError(
            "evidence root must be an available path without symbolic components"
        ) from exc
    except DecisionRecordError:
        for descriptor in reversed(descriptors):
            os.close(descriptor)
        raise


def _evidence_root_matches(
    root_descriptor: int, root_identity: tuple[int, int],
    chain: list[tuple[int, str, int, tuple[int, int]]],
) -> bool:
    try:
        root_metadata = os.fstat(root_descriptor)
        if not stat.S_ISDIR(root_metadata.st_mode) or _identity(root_metadata) != root_identity:
            return False
        for parent, component, descriptor, identity in chain:
            opened = os.fstat(descriptor)
            live = os.stat(component, dir_fd=parent, follow_symlinks=False)
            if (
                not stat.S_ISDIR(opened.st_mode)
                or not stat.S_ISDIR(live.st_mode)
                or _identity(opened) != identity
                or _identity(live) != identity
            ):
                return False
    except OSError:
        return False
    return True


def _verify_one_evidence(root_descriptor: int,
                         root_identity: tuple[int, int], reference: str,
                         expected_digest: str, aggregate_remaining: int,
                         root_chain: list[tuple[int, str, int, tuple[int, int]]]) -> int:
    parts = _evidence_parts(reference)
    descriptors: list[int] = []
    parent_descriptor = root_descriptor
    parent_entries: list[tuple[int, str, tuple[int, int]]] = []
    file_descriptor: int | None = None
    try:
        for component in parts[:-1]:
            try:
                descriptor = os.open(
                    component,
                    os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
                    | getattr(os, "O_NOFOLLOW", 0),
                    dir_fd=parent_descriptor,
                )
            except OSError as exc:
                raise DecisionRecordError(
                    f"evidence directory is unavailable or symbolic: {reference}"
                ) from exc
            descriptors.append(descriptor)
            metadata = os.fstat(descriptor)
            identity = _identity(metadata)
            if not stat.S_ISDIR(metadata.st_mode):
                raise DecisionRecordError(
                    f"evidence path component is not a directory: {reference}"
                )
            parent_entries.append((parent_descriptor, component, identity))
            parent_descriptor = descriptor

        try:
            file_descriptor = os.open(
                parts[-1],
                os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
                | getattr(os, "O_NONBLOCK", 0),
                dir_fd=parent_descriptor,
            )
        except OSError as exc:
            raise DecisionRecordError(
                f"evidence file is unavailable or symbolic: {reference}"
            ) from exc
        before = os.fstat(file_descriptor)
        if not stat.S_ISREG(before.st_mode):
            raise DecisionRecordError(f"evidence must be a regular file: {reference}")
        if before.st_size > MAX_EVIDENCE_BYTES:
            raise DecisionRecordError(
                f"evidence exceeds the 16 MiB file limit: {reference}"
            )
        if before.st_size > aggregate_remaining:
            raise DecisionRecordError(
                "performed evidence exceeds the 64 MiB aggregate limit"
            )
        read_limit = min(MAX_EVIDENCE_BYTES, aggregate_remaining)
        stable_before = _stable_file_metadata(before)
        digest = hashlib.sha256()
        bytes_read = 0
        while True:
            chunk = os.read(
                file_descriptor,
                min(1024 * 1024, read_limit + 1 - bytes_read),
            )
            if not chunk:
                break
            bytes_read += len(chunk)
            if bytes_read > read_limit:
                raise DecisionRecordError(
                    "performed evidence exceeds its bounded read limit"
                )
            digest.update(chunk)
        after = os.fstat(file_descriptor)
        live = os.stat(parts[-1], dir_fd=parent_descriptor, follow_symlinks=False)
        if (
            _stable_file_metadata(after) != stable_before
            or not stat.S_ISREG(live.st_mode)
            or _identity(live) != _identity(before)
            or bytes_read != before.st_size
        ):
            raise DecisionRecordError(f"evidence changed while it was read: {reference}")
        for descriptor, component, identity in parent_entries:
            try:
                live_directory = os.stat(
                    component, dir_fd=descriptor, follow_symlinks=False
                )
            except OSError as exc:
                raise DecisionRecordError(
                    f"evidence path changed while it was read: {reference}"
                ) from exc
            if (
                not stat.S_ISDIR(live_directory.st_mode)
                or _identity(live_directory) != identity
            ):
                raise DecisionRecordError(
                    f"evidence path changed while it was read: {reference}"
                )
        if not _evidence_root_matches(root_descriptor, root_identity, root_chain):
            raise DecisionRecordError("evidence root changed during verification")
        if digest.hexdigest() != expected_digest:
            raise DecisionRecordError(f"evidence SHA-256 mismatch: {reference}")
        return bytes_read
    except OSError as exc:
        raise DecisionRecordError(f"evidence cannot be read safely: {reference}") from exc
    finally:
        if file_descriptor is not None:
            os.close(file_descriptor)
        for descriptor in reversed(descriptors):
            os.close(descriptor)


def verify_evidence_content(record: dict[str, Any], evidence_root_value: str | Path
                            ) -> tuple[tuple[str, str, int], ...]:
    """Verify performed scenario bytes against their recorded SHA-256 values."""
    validate_record(record)
    root_input = Path(evidence_root_value)
    if (
        not root_input.is_absolute()
        or os.path.normpath(os.fspath(root_input)) != os.fspath(root_input)
    ):
        raise DecisionRecordError("evidence root must be an absolute normalized path")
    root_descriptor, root_identity, root_descriptors, root_chain = _open_evidence_root(
        root_input
    )
    verified: list[tuple[str, str, int]] = []
    total_bytes = 0
    try:
        for scenario_id in SCENARIO_IDS:
            scenario = record["scenarios"][scenario_id]
            if scenario["status"] == "not_performed":
                continue
            size = _verify_one_evidence(
                root_descriptor, root_identity,
                scenario["evidence"], scenario["sha256"],
                MAX_TOTAL_EVIDENCE_BYTES - total_bytes,
                root_chain,
            )
            total_bytes += size
            if total_bytes > MAX_TOTAL_EVIDENCE_BYTES:
                raise DecisionRecordError(
                    "performed evidence exceeds the 64 MiB aggregate limit"
                )
            verified.append((scenario_id, scenario["sha256"], size))
        if not _evidence_root_matches(root_descriptor, root_identity, root_chain):
            raise DecisionRecordError("evidence root changed during verification")
    finally:
        for descriptor in reversed(root_descriptors):
            os.close(descriptor)
    return tuple(verified)


def _git_snapshot(root: Path, label: str) -> tuple[str, str]:
    commands = (
        ("top level", ["rev-parse", "--show-toplevel"]),
        ("HEAD", ["rev-parse", "--verify", "HEAD"]),
        ("status", ["status", "--porcelain=v1", "--untracked-files=normal"]),
    )
    values: list[str] = []
    for name, arguments in commands:
        try:
            result = subprocess.run(
                ["git", "-C", os.fspath(root), *arguments],
                check=False, capture_output=True, text=True, timeout=15,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise DecisionRecordError(f"{label} Git {name} inspection failed") from exc
        if result.returncode != 0:
            raise DecisionRecordError(f"{label} is not an inspectable Git checkout")
        values.append(result.stdout.rstrip("\n"))
    top_level, head, status_text = values
    try:
        top_path = Path(top_level).resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise DecisionRecordError(f"{label} Git top level is unavailable") from exc
    if top_path != root:
        raise DecisionRecordError(f"{label} must name its Git top level")
    if SHA_PATTERN.fullmatch(head) is None:
        raise DecisionRecordError(f"{label} HEAD is not a full lowercase SHA")
    if status_text:
        raise DecisionRecordError(f"{label} must be clean")
    return head, status_text


def _control_tool_matches(root: Path) -> bool:
    candidate = root / "examples" / "m5_decision_record.py"
    try:
        metadata = os.stat(candidate, follow_symlinks=False)
        running = Path(__file__).resolve(strict=True)
        return (
            stat.S_ISREG(metadata.st_mode)
            and not candidate.is_symlink()
            and candidate.read_bytes() == running.read_bytes()
        )
    except OSError:
        return False


def session_stage(record: dict[str, Any]) -> str:
    """Return the next allowed human-controlled M5 session stage."""
    validate_record(record)
    if record["candidate"]["choice"] not in {"retained_v4", "superseding"}:
        raise DecisionRecordError("session preflight requires an exact selected candidate")
    decisions = record["decisions"]
    if decisions["m5"] != "pending":
        return "disposition_recorded"
    blocking_values = {"request_changes", "defer", "rejected"}
    if any(decisions[field] in blocking_values for field in (
        "d004", "d005", "d006", "p3", "p4", "p5", "residual_risk",
    )):
        return "blocked_by_prerequisite"
    if decisions["m4"] in {"request_changes", "defer"}:
        return "blocked_by_m4"
    if decisions["m4"] not in {"approve", "approve_with_conditions"}:
        return "observation_ready"
    statuses = [scenario["status"] for scenario in record["scenarios"].values()]
    if "failed" in statuses:
        return "blocked_by_scenario"
    if all(status == "passed" for status in statuses):
        return "m5_disposition_ready"
    return "m5_scenario_ready"


def preflight_session(record_path_value: str | Path, control_root_value: str | Path,
                      candidate_root_value: str | Path,
                      evidence_root_value: str | Path | None = None
                      ) -> tuple[dict[str, Any], str, str]:
    """Validate a two-root session without creating a sponsor decision."""
    record_path = Path(record_path_value)
    record = load_record(record_path)
    try:
        resolved_record_path = record_path.resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise DecisionRecordError("decision record path is unavailable") from exc
    first_digest = semantic_sha256(record)
    control_root, control_fd, control_identity = _open_root(control_root_value, "control root")
    candidate_fd: int | None = None
    try:
        candidate_root, candidate_fd, candidate_identity = _open_root(
            candidate_root_value, "candidate root"
        )
        if control_identity == candidate_identity:
            raise DecisionRecordError("control and candidate roots must be distinct")
        if (resolved_record_path.is_relative_to(control_root)
                or resolved_record_path.is_relative_to(candidate_root)):
            raise DecisionRecordError("decision record must remain outside both source roots")
        control_head, control_status = _git_snapshot(control_root, "control root")
        candidate_head, candidate_status = _git_snapshot(candidate_root, "candidate root")
        if not _control_tool_matches(control_root):
            raise DecisionRecordError("control root does not contain the executing validator")
        if candidate_head != record["candidate"]["commit_sha"]:
            raise DecisionRecordError("candidate root HEAD does not match the decision record")
        scenario_activity = any(
            scenario["status"] != "not_performed"
            for scenario in record["scenarios"].values()
        )
        if scenario_activity and evidence_root_value is None:
            raise DecisionRecordError("performed scenarios require --evidence-root")
        if evidence_root_value is not None:
            try:
                evidence_root = Path(evidence_root_value).resolve(strict=True)
            except (OSError, RuntimeError) as exc:
                raise DecisionRecordError("evidence root is unavailable") from exc
            if (
                evidence_root.is_relative_to(control_root)
                or evidence_root.is_relative_to(candidate_root)
            ):
                raise DecisionRecordError(
                    "evidence root must remain outside both source roots"
                )
            verify_evidence_content(record, evidence_root_value)
        stage = session_stage(record)
        if (
            not _root_matches(control_root, control_fd, control_identity)
            or not _root_matches(candidate_root, candidate_fd, candidate_identity)
            or _git_snapshot(control_root, "control root") != (control_head, control_status)
            or _git_snapshot(candidate_root, "candidate root") != (candidate_head, candidate_status)
            or not _control_tool_matches(control_root)
        ):
            raise DecisionRecordError("session roots changed during preflight")
        final_record = load_record(record_path)
        if semantic_sha256(final_record) != first_digest:
            raise DecisionRecordError("decision record changed during preflight")
    finally:
        if candidate_fd is not None:
            os.close(candidate_fd)
        os.close(control_fd)
    return record, stage, control_head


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
    preflight = commands.add_parser(
        "preflight", help="validate distinct control and exact-candidate session roots"
    )
    preflight.add_argument("record", type=Path)
    preflight.add_argument("--control-root", required=True, type=Path)
    preflight.add_argument("--candidate-root", required=True, type=Path)
    preflight.add_argument("--evidence-root", type=Path)
    verify = commands.add_parser(
        "verify-evidence", help="verify performed scenario evidence content"
    )
    verify.add_argument("record", type=Path)
    verify.add_argument("--evidence-root", required=True, type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "prepare":
            record = prepare_record(args.output)
            _print_result(record, args.output)
        elif args.command == "inspect":
            record = load_record(args.record)
            _print_result(record, args.record)
        elif args.command == "preflight":
            record, stage, control_head = preflight_session(
                args.record, args.control_root, args.candidate_root, args.evidence_root
            )
            _print_result(record, args.record)
            print(f"control-head: {control_head}")
            print(f"candidate-head: {record['candidate']['commit_sha']}")
            print(f"session-stage: {stage}")
            print("boundary: preflight only; no observation or sponsor decision is created")
            if stage.startswith("blocked_"):
                return 1
        else:
            record = load_record(args.record)
            verified = verify_evidence_content(record, args.evidence_root)
            _print_result(record, args.record)
            for scenario_id, digest, size in verified:
                print(
                    f"evidence: {scenario_id} verified sha256={digest} bytes={size}"
                )
            if verified:
                print(f"evidence-content: verified ({len(verified)}/{len(verified)})")
            else:
                print("evidence-content: not-applicable (0 performed scenarios)")
            print(
                "boundary: local path/content/digest coherence only; "
                "producer, time, semantics and authority are not proven"
            )
    except DecisionRecordError as exc:
        print(f"m5-decision-record: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
