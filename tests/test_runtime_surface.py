"""Lock the intended source, public API, and built-wheel runtime surface."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import tomllib
import unittest
import zipfile

import chimera


ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "docs" / "runtime-surface-v1.json"
VERIFIER = ROOT / "scripts" / "verify_runtime_surface.py"
PACKAGE_FILES = ("LICENSE", "README.md", "pyproject.toml")
PACKAGE_DIRECTORIES = ("chimera",)


def _copy_packaging_source(source_root: Path, destination: Path) -> None:
    destination.mkdir()
    for name in PACKAGE_FILES:
        source = source_root / name
        if source.is_symlink() or not source.is_file():
            raise RuntimeError(f"packaging file must be regular and non-symbolic: {name}")
        shutil.copyfile(source, destination / name)
    for name in PACKAGE_DIRECTORIES:
        source = source_root / name
        if source.is_symlink() or not source.is_dir():
            raise RuntimeError(f"packaging directory must be real and non-symbolic: {name}")
        if any(candidate.is_symlink() for candidate in source.rglob("*")):
            raise RuntimeError(f"packaging directory contains a symbolic link: {name}")
        shutil.copytree(
            source,
            destination / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"),
            copy_function=shutil.copyfile,
        )


def _residue_snapshot(root: Path) -> tuple[tuple[str, str, bytes], ...]:
    records: list[tuple[str, str, bytes]] = []
    for name in ("build", "project_chimera.egg-info"):
        candidate = root / name
        if not candidate.exists() and not candidate.is_symlink():
            continue
        for path in (candidate, *sorted(candidate.rglob("*"))):
            relative = path.relative_to(root).as_posix()
            if path.is_symlink():
                records.append((relative, "symlink", os.readlink(path).encode()))
            elif path.is_dir():
                records.append((relative, "directory", b""))
            elif path.is_file():
                records.append((relative, "file", path.read_bytes()))
            else:
                records.append((relative, "other", b""))
    return tuple(records)


def _build_isolated_wheel(workspace: Path, label: str,
                          barrier: threading.Barrier) -> tuple[Path, Path]:
    source = workspace / f"source-{label}"
    wheel_dir = workspace / f"wheel-{label}"
    _copy_packaging_source(ROOT, source)
    wheel_dir.mkdir()
    environment = os.environ.copy()
    environment.update({
        "LC_ALL": "C",
        "PIP_CONFIG_FILE": os.devnull,
        "PIP_NO_INPUT": "1",
        "PIP_NO_INDEX": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONNOUSERSITE": "1",
        "PYTHONUTF8": "1",
        "TZ": "UTC",
    })
    barrier.wait(timeout=30)
    result = subprocess.run(
        [
            sys.executable, "-m", "pip", "wheel",
            "--disable-pip-version-check", "--no-cache-dir", "--no-index",
            "--no-deps", "--no-build-isolation", "--wheel-dir", str(wheel_dir), ".",
        ],
        cwd=source,
        env=environment,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(
            f"isolated wheel build {label} failed:\n{result.stdout}\n{result.stderr}"
        )
    wheels = list(wheel_dir.glob("*.whl"))
    if len(wheels) != 1:
        raise RuntimeError(f"isolated build {label} expected one wheel, found {len(wheels)}")
    return source, wheels[0]


class RuntimeSurfaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = json.loads(CONTRACT.read_text(encoding="utf-8"))
        cls.temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temporary.cleanup)
        workspace = Path(cls.temporary.name)
        cls.residue_before = _residue_snapshot(ROOT)
        barrier = threading.Barrier(2)
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = [
                executor.submit(_build_isolated_wheel, workspace, label, barrier)
                for label in ("a", "b")
            ]
            results = [future.result(timeout=150) for future in futures]
        cls.sources = tuple(source for source, _ in results)
        cls.wheels = tuple(wheel for _, wheel in results)
        cls.wheel = cls.wheels[0]
        cls.residue_after = _residue_snapshot(ROOT)

    def test_contract_matches_source_metadata_and_public_api(self):
        self.assertEqual(
            {
                "schema_version", "distribution", "package", "console_scripts",
                "wheel", "public_api",
            },
            set(self.document),
        )
        project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        distribution = self.document["distribution"]
        self.assertEqual(distribution["name"], project["project"]["name"])
        self.assertEqual(distribution["version"], project["project"]["version"])
        self.assertEqual(distribution["requires_python"], project["project"]["requires-python"])
        self.assertEqual(distribution["license"], project["project"]["license"])
        self.assertEqual(distribution["runtime_dependencies"], project["project"]["dependencies"])
        self.assertEqual(self.document["console_scripts"], project["project"]["scripts"])
        self.assertEqual([self.document["package"]["name"]], project["tool"]["setuptools"]["packages"])
        self.assertEqual([], self.document["package"]["package_data"])

        source_modules = sorted(path.stem for path in (ROOT / "chimera").glob("*.py"))
        self.assertEqual(sorted(self.document["package"]["modules"]), source_modules)
        public_api = self.document["public_api"]
        self.assertEqual(len(public_api), len(set(public_api)))
        self.assertEqual(public_api, chimera.__all__)
        self.assertTrue(all(hasattr(chimera, name) for name in public_api))

    def test_built_wheel_matches_contract(self):
        for wheel in self.wheels:
            result = subprocess.run(
                [sys.executable, str(VERIFIER), str(wheel), str(CONTRACT)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
            with self.subTest(wheel=wheel):
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("runtime-surface: passed", result.stdout)

    def test_concurrent_builds_are_private_and_leave_checkout_residue_unchanged(self):
        self.assertEqual(2, len(set(source.resolve() for source in self.sources)))
        self.assertEqual(2, len(set(wheel.resolve() for wheel in self.wheels)))
        for source in self.sources:
            self.assertFalse(source.is_relative_to(ROOT))
            self.assertEqual(
                {*PACKAGE_FILES, *PACKAGE_DIRECTORIES},
                {path.name for path in source.iterdir()} - {
                    "build", "project_chimera.egg-info",
                },
            )
        self.assertEqual(self.residue_before, self.residue_after)

    def test_source_copy_rejects_symbolic_packaging_input(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            destination = root / "destination"
            source.mkdir()
            for name in PACKAGE_FILES:
                (source / name).write_text("test", encoding="utf-8")
            real_package = root / "real-chimera"
            real_package.mkdir()
            (source / "chimera").symlink_to(real_package, target_is_directory=True)
            with self.assertRaisesRegex(RuntimeError, "non-symbolic"):
                _copy_packaging_source(source, destination)

    def test_verifier_rejects_unexpected_wheel_member(self):
        changed = Path(self.temporary.name, "unexpected.whl")
        shutil.copyfile(self.wheel, changed)
        with zipfile.ZipFile(changed, "a") as archive:
            archive.writestr("tests/leaked.py", "raise AssertionError('not packaged')\n")
        result = subprocess.run(
            [sys.executable, str(VERIFIER), str(changed), str(CONTRACT)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("unexpected=['tests/leaked.py']", result.stderr)

    def test_verifier_rejects_boolean_schema_version(self):
        changed = dict(self.document)
        changed["schema_version"] = True
        contract = Path(self.temporary.name, "boolean-schema.json")
        contract.write_text(json.dumps(changed), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(VERIFIER), str(self.wheel), str(contract)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("schema_version must be 1", result.stderr)


if __name__ == "__main__":
    unittest.main()
