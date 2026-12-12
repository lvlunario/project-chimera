"""Lock the intended source, public API, and built-wheel runtime surface."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
import zipfile

import chimera


ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "docs" / "runtime-surface-v1.json"
VERIFIER = ROOT / "scripts" / "verify_runtime_surface.py"


class RuntimeSurfaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = json.loads(CONTRACT.read_text(encoding="utf-8"))
        cls.temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temporary.cleanup)
        wheel_dir = Path(cls.temporary.name, "wheel")
        wheel_dir.mkdir()
        result = subprocess.run(
            [
                sys.executable, "-m", "pip", "wheel",
                "--disable-pip-version-check", "--no-deps", "--no-build-isolation",
                "--wheel-dir", str(wheel_dir), str(ROOT),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        if result.returncode:
            raise RuntimeError(f"wheel build failed: {result.stderr}")
        wheels = list(wheel_dir.glob("*.whl"))
        if len(wheels) != 1:
            raise RuntimeError(f"expected one wheel, found {len(wheels)}")
        cls.wheel = wheels[0]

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
        result = subprocess.run(
            [sys.executable, str(VERIFIER), str(self.wheel), str(CONTRACT)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("runtime-surface: passed", result.stdout)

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
