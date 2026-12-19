#!/usr/bin/env python3
"""Verify a Chimera wheel against the versioned runtime-surface contract."""
from __future__ import annotations

import base64
import configparser
import csv
from email.parser import BytesParser
from email.policy import default
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import zipfile


class SurfaceError(ValueError):
    """The built wheel does not match the declared runtime surface."""


def _contract(path: Path) -> dict:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise SurfaceError(f"cannot read surface contract: {exc}") from exc
    if not isinstance(document, dict) or set(document) != {
        "schema_version", "distribution", "package", "console_scripts",
        "wheel", "public_api",
    }:
        raise SurfaceError("surface contract has unexpected top-level fields")
    if type(document["schema_version"]) is not int or document["schema_version"] != 1:
        raise SurfaceError("surface contract schema_version must be 1")
    distribution = document["distribution"]
    package = document["package"]
    scripts = document["console_scripts"]
    wheel = document["wheel"]
    if not isinstance(distribution, dict) or set(distribution) != {
        "name", "version", "requires_python", "license", "runtime_dependencies",
    }:
        raise SurfaceError("distribution contract fields are invalid")
    if not all(isinstance(distribution[field], str) and distribution[field] for field in (
        "name", "version", "requires_python", "license",
    )) or distribution["runtime_dependencies"] != []:
        raise SurfaceError("distribution contract values are invalid")
    if not isinstance(package, dict) or set(package) != {
        "name", "modules", "package_data",
    } or not isinstance(package["name"], str) or not package["name"]:
        raise SurfaceError("package contract fields are invalid")
    if package["package_data"] != []:
        raise SurfaceError("v1 contract requires zero package data")
    if not isinstance(scripts, dict) or not scripts or not all(
        isinstance(name, str) and name and isinstance(target, str) and target
        for name, target in scripts.items()
    ):
        raise SurfaceError("console_scripts contract is invalid")
    if not isinstance(wheel, dict) or set(wheel) != {
        "purelib", "tag", "license_file",
    } or wheel["purelib"] is not True or not all(
        isinstance(wheel[field], str) and wheel[field]
        for field in ("tag", "license_file")
    ):
        raise SurfaceError("wheel contract fields are invalid")
    if not isinstance(document["public_api"], list) or not all(
        isinstance(name, str) and name for name in document["public_api"]
    ):
        raise SurfaceError("public_api must be a list of nonempty strings")
    if len(document["public_api"]) != len(set(document["public_api"])):
        raise SurfaceError("public_api contains a duplicate")
    modules = package["modules"]
    if not isinstance(modules, list) or not all(
        isinstance(name, str) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name)
        for name in modules
    ):
        raise SurfaceError("package modules are invalid")
    if len(modules) != len(set(modules)):
        raise SurfaceError("package modules contain a duplicate")
    return document


def _normalized(value: str) -> str:
    return re.sub(r"[-_.]+", "_", value)


def _normalized_version(value: str) -> str:
    return re.sub(r"[-_]+", "_", value)


def _safe_member(info: zipfile.ZipInfo) -> None:
    name = info.filename
    path = PurePosixPath(name)
    if not name or "\\" in name or path.is_absolute() or ".." in path.parts:
        raise SurfaceError(f"unsafe wheel member path: {name!r}")
    mode = info.external_attr >> 16
    if stat.S_IFMT(mode) == stat.S_IFLNK:
        raise SurfaceError(f"symbolic-link wheel member is forbidden: {name}")
    if info.is_dir():
        raise SurfaceError(f"directory wheel member is forbidden: {name}")


def _entry_points(payload: bytes) -> dict[str, str]:
    parser = configparser.ConfigParser(interpolation=None)
    parser.optionxform = str
    try:
        parser.read_string(payload.decode("utf-8"))
    except (UnicodeError, configparser.Error) as exc:
        raise SurfaceError(f"invalid entry_points.txt: {exc}") from exc
    if parser.sections() != ["console_scripts"]:
        raise SurfaceError("entry_points.txt must contain only console_scripts")
    return dict(parser.items("console_scripts"))


def _verify_record(archive: zipfile.ZipFile, names: list[str], record_name: str) -> None:
    try:
        rows = list(csv.reader(io.StringIO(
            archive.read(record_name).decode("utf-8"), newline=""
        )))
    except (KeyError, UnicodeError, csv.Error) as exc:
        raise SurfaceError(f"invalid RECORD: {exc}") from exc
    if any(len(row) != 3 for row in rows):
        raise SurfaceError("RECORD rows must have exactly three fields")
    paths = [row[0] for row in rows]
    if len(paths) != len(set(paths)) or set(paths) != set(names):
        raise SurfaceError("RECORD must list every wheel member exactly once")
    for path, digest, size in rows:
        if path == record_name:
            if digest or size:
                raise SurfaceError("RECORD must leave its own hash and size empty")
            continue
        payload = archive.read(path)
        expected = base64.urlsafe_b64encode(hashlib.sha256(payload).digest()).rstrip(b"=")
        if digest != f"sha256={expected.decode('ascii')}" or size != str(len(payload)):
            raise SurfaceError(f"RECORD identity mismatch: {path}")


def verify(wheel_path: Path, contract_path: Path) -> None:
    contract = _contract(contract_path)
    distribution = contract["distribution"]
    package = contract["package"]
    wheel = contract["wheel"]
    if package.get("package_data") != [] or distribution.get("runtime_dependencies") != []:
        raise SurfaceError("v1 contract requires zero package data and runtime dependencies")
    dist_info = (
        f"{_normalized(distribution['name'])}-"
        f"{_normalized_version(distribution['version'])}.dist-info"
    )
    record_name = f"{dist_info}/RECORD"
    expected = {
        *(f"{package['name']}/{module}.py" for module in package["modules"]),
        f"{dist_info}/licenses/{wheel['license_file']}",
        f"{dist_info}/METADATA",
        f"{dist_info}/WHEEL",
        f"{dist_info}/entry_points.txt",
        f"{dist_info}/top_level.txt",
        record_name,
    }
    try:
        archive = zipfile.ZipFile(wheel_path)
    except (OSError, zipfile.BadZipFile) as exc:
        raise SurfaceError(f"cannot open wheel: {exc}") from exc
    with archive:
        infos = archive.infolist()
        names = [info.filename for info in infos]
        if len(names) != len(set(names)):
            raise SurfaceError("wheel contains duplicate member names")
        for info in infos:
            _safe_member(info)
        missing = sorted(expected - set(names))
        unexpected = sorted(set(names) - expected)
        if missing or unexpected:
            raise SurfaceError(
                f"wheel member mismatch; missing={missing}, unexpected={unexpected}"
            )
        metadata = BytesParser(policy=default).parsebytes(
            archive.read(f"{dist_info}/METADATA")
        )
        checks = {
            "Name": distribution["name"],
            "Version": distribution["version"],
            "Requires-Python": distribution["requires_python"],
            "License-Expression": distribution["license"],
        }
        for field, expected_value in checks.items():
            if metadata.get_all(field, []) != [expected_value]:
                raise SurfaceError(f"METADATA {field} mismatch")
        if metadata.get_all("Requires-Dist", []) != distribution["runtime_dependencies"]:
            raise SurfaceError("METADATA runtime dependencies mismatch")
        if archive.read(f"{dist_info}/top_level.txt") != (
            f"{package['name']}\n".encode("utf-8")
        ):
            raise SurfaceError("top_level.txt mismatch")
        if _entry_points(archive.read(f"{dist_info}/entry_points.txt")) != (
            contract["console_scripts"]
        ):
            raise SurfaceError("console-script surface mismatch")
        wheel_metadata = BytesParser(policy=default).parsebytes(
            archive.read(f"{dist_info}/WHEEL")
        )
        if wheel_metadata.get("Root-Is-Purelib") != str(wheel["purelib"]).lower():
            raise SurfaceError("wheel purelib declaration mismatch")
        if wheel_metadata.get_all("Tag", []) != [wheel["tag"]]:
            raise SurfaceError("wheel compatibility tag mismatch")
        _verify_record(archive, names, record_name)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: verify_runtime_surface.py WHEEL CONTRACT", file=sys.stderr)
        return 2
    try:
        verify(Path(argv[1]), Path(argv[2]))
    except SurfaceError as exc:
        print(f"runtime surface invalid: {exc}", file=sys.stderr)
        return 1
    print(f"runtime-surface: passed ({argv[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
