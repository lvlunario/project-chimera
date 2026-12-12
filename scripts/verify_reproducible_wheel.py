#!/usr/bin/env python3
"""Verify bounded wheel byte repeatability under one pinned build context."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from importlib import metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile


class ReproducibilityError(ValueError):
    """The repeatability contract or paired build is invalid."""


_FIELDS = {
    "schema_version", "source_date_epoch", "source_mtime_epochs",
    "python_hash_seeds", "source_files", "source_directories",
    "build_tools", "pip_flags", "claim",
}
_TOOLS = {"packaging", "setuptools", "wheel"}
_CLAIM = "same-source-same-host-interpreter-pinned-toolchain"


def load_contract(path: Path) -> dict:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ReproducibilityError(f"cannot read repeatability contract: {exc}") from exc
    if not isinstance(document, dict) or set(document) != _FIELDS:
        raise ReproducibilityError("repeatability contract has unexpected fields")
    if type(document["schema_version"]) is not int or document["schema_version"] != 1:
        raise ReproducibilityError("schema_version must be integer 1")
    epoch = document["source_date_epoch"]
    if (
        type(epoch) is not int or not 315532800 <= epoch <= 4354819198
        or epoch % 2
    ):
        raise ReproducibilityError(
            "source_date_epoch must be an even integer in the ZIP timestamp range"
        )
    mtimes = document["source_mtime_epochs"]
    if (
        not isinstance(mtimes, list) or len(mtimes) != 2
        or any(type(value) is not int for value in mtimes)
        or len(set(mtimes)) != 2
    ):
        raise ReproducibilityError("source_mtime_epochs must contain two distinct integers")
    seeds = document["python_hash_seeds"]
    if (
        not isinstance(seeds, list) or len(seeds) != 2
        or any(not isinstance(value, str) or not value.isdecimal() for value in seeds)
        or len(set(seeds)) != 2
    ):
        raise ReproducibilityError("python_hash_seeds must contain two distinct numeric strings")
    for field in ("source_files", "source_directories", "pip_flags"):
        values = document[field]
        if (
            not isinstance(values, list) or not values
            or any(not isinstance(value, str) or not value for value in values)
            or len(values) != len(set(values))
        ):
            raise ReproducibilityError(f"{field} must contain unique nonempty strings")
    source_names = [*document["source_files"], *document["source_directories"]]
    if (
        len(source_names) != len(set(source_names))
        or any(
            name in {".", ".."} or "/" in name or "\\" in name
            for name in source_names
        )
    ):
        raise ReproducibilityError(
            "source inputs must be distinct safe top-level names"
        )
    tools = document["build_tools"]
    if (
        not isinstance(tools, dict) or set(tools) != _TOOLS
        or any(not isinstance(value, str) or not value for value in tools.values())
    ):
        raise ReproducibilityError("build_tools must pin packaging, setuptools and wheel")
    if document["claim"] != _CLAIM:
        raise ReproducibilityError("repeatability claim is invalid")
    return document


def _copy_source(root: Path, destination: Path, contract: dict, mtime: int) -> None:
    destination.mkdir()
    names = [*contract["source_files"], *contract["source_directories"]]
    for name in names:
        source = root / name
        if source.is_symlink():
            raise ReproducibilityError(f"source input must not be a symbolic link: {name}")
        if name in contract["source_files"]:
            if not source.is_file():
                raise ReproducibilityError(f"source file is missing: {name}")
            shutil.copyfile(source, destination / name)
        else:
            if not source.is_dir():
                raise ReproducibilityError(f"source directory is missing: {name}")
            for candidate in source.rglob("*"):
                if candidate.is_symlink():
                    raise ReproducibilityError(
                        f"source input must not be a symbolic link: {candidate.relative_to(root)}"
                    )
            shutil.copytree(
                source,
                destination / name,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"),
                copy_function=shutil.copyfile,
            )
    for candidate in sorted(destination.rglob("*"), reverse=True):
        os.utime(candidate, (mtime, mtime), follow_symlinks=False)
    os.utime(destination, (mtime, mtime), follow_symlinks=False)


def _tree_digest(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(candidate for candidate in root.rglob("*") if candidate.is_file()):
        relative = path.relative_to(root).as_posix().encode("utf-8")
        payload = path.read_bytes()
        digest.update(len(relative).to_bytes(8, "big"))
        digest.update(relative)
        digest.update(len(payload).to_bytes(8, "big"))
        digest.update(payload)
    return digest.hexdigest()


def _build(source: Path, output: Path, contract: dict, hash_seed: str) -> Path:
    output.mkdir()
    environment = os.environ.copy()
    environment.update({
        "LC_ALL": "C",
        "PIP_CONFIG_FILE": os.devnull,
        "PIP_NO_INPUT": "1",
        "PIP_NO_INDEX": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONHASHSEED": hash_seed,
        "PYTHONNOUSERSITE": "1",
        "PYTHONUTF8": "1",
        "SOURCE_DATE_EPOCH": str(contract["source_date_epoch"]),
        "TZ": "UTC",
    })
    command = [
        sys.executable, "-m", "pip", "wheel", *contract["pip_flags"],
        "--wheel-dir", str(output), str(source),
    ]
    result = subprocess.run(
        command, cwd=source, env=environment, capture_output=True, text=True,
        timeout=120, check=False,
    )
    if result.returncode:
        raise ReproducibilityError(f"wheel build failed: {result.stderr.strip()}")
    wheels = list(output.glob("*.whl"))
    if len(wheels) != 1:
        raise ReproducibilityError(f"expected one wheel, found {len(wheels)}")
    return wheels[0]


def _expected_zip_time(epoch: int) -> tuple[int, int, int, int, int, int]:
    moment = datetime.fromtimestamp(epoch, timezone.utc)
    return (moment.year, moment.month, moment.day, moment.hour, moment.minute, moment.second)


def verify_pair(first: Path, second: Path, epoch: int) -> dict[str, object]:
    if first.resolve() == second.resolve():
        raise ReproducibilityError("paired wheels must be distinct files")
    if first.name != second.name:
        raise ReproducibilityError("paired wheel filenames differ")
    expected_time = _expected_zip_time(epoch)
    for wheel_path in (first, second):
        try:
            with zipfile.ZipFile(wheel_path) as archive:
                timestamps = {info.date_time for info in archive.infolist()}
        except (OSError, zipfile.BadZipFile) as exc:
            raise ReproducibilityError(f"cannot inspect wheel: {exc}") from exc
        if timestamps != {expected_time}:
            raise ReproducibilityError(
                f"wheel ZIP timestamps differ from SOURCE_DATE_EPOCH: {sorted(timestamps)}"
            )
    first_bytes = first.read_bytes()
    second_bytes = second.read_bytes()
    if len(first_bytes) != len(second_bytes):
        raise ReproducibilityError("paired wheel sizes differ")
    first_sha = hashlib.sha256(first_bytes).hexdigest()
    second_sha = hashlib.sha256(second_bytes).hexdigest()
    if first_sha != second_sha or first_bytes != second_bytes:
        raise ReproducibilityError("paired wheel bytes differ")
    return {"filename": first.name, "size": len(first_bytes), "sha256": first_sha}


def _verify_surface(root: Path, wheel: Path) -> None:
    result = subprocess.run(
        [
            sys.executable, str(root / "scripts" / "verify_runtime_surface.py"),
            str(wheel), str(root / "docs" / "runtime-surface-v1.json"),
        ],
        cwd=root, capture_output=True, text=True, timeout=30, check=False,
    )
    if result.returncode:
        raise ReproducibilityError(f"runtime-surface verification failed: {result.stderr.strip()}")


def _verify_toolchain(contract: dict) -> None:
    for package, expected in contract["build_tools"].items():
        try:
            actual = metadata.version(package)
        except metadata.PackageNotFoundError as exc:
            raise ReproducibilityError(f"required build tool is missing: {package}") from exc
        if actual != expected:
            raise ReproducibilityError(
                f"build tool version mismatch: {package} expected {expected}, found {actual}"
            )


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    try:
        if sys.version_info < (3, 11):
            raise ReproducibilityError("Python 3.11 or newer is required")
        contract = load_contract(root / "docs" / "reproducible-wheel-v1.json")
        _verify_toolchain(contract)
        previous_umask = os.umask(0o022)
        try:
            with tempfile.TemporaryDirectory(prefix="chimera-wheel-repeatability-") as temporary:
                workspace = Path(temporary)
                sources = [workspace / "source-a", workspace / "source-b"]
                outputs = [workspace / "wheel-a", workspace / "wheel-b"]
                for source, mtime in zip(sources, contract["source_mtime_epochs"], strict=True):
                    _copy_source(root, source, contract, mtime)
                if _tree_digest(sources[0]) != _tree_digest(sources[1]):
                    raise ReproducibilityError("paired source copies are not byte-identical")
                wheels = [
                    _build(source, output, contract, seed)
                    for source, output, seed in zip(
                        sources, outputs, contract["python_hash_seeds"], strict=True
                    )
                ]
                for wheel in wheels:
                    _verify_surface(root, wheel)
                evidence = verify_pair(wheels[0], wheels[1], contract["source_date_epoch"])
        finally:
            os.umask(previous_umask)
    except (OSError, ReproducibilityError, subprocess.SubprocessError) as exc:
        print(f"reproducible-wheel: failed: {exc}", file=sys.stderr)
        return 1
    tools = ", ".join(
        f"{name}=={version}" for name, version in contract["build_tools"].items()
    )
    print(f"reproducible-wheel: toolchain Python {sys.version.split()[0]}, {tools}")
    print(
        "reproducible-wheel: passed "
        f"({evidence['filename']}, {evidence['size']} bytes, sha256={evidence['sha256']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
