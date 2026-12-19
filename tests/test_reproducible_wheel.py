"""Exercise the bounded same-toolchain wheel repeatability control."""
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from scripts.verify_reproducible_wheel import (
    ReproducibilityError,
    load_contract,
    verify_pair,
)


ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "docs" / "reproducible-wheel-v1.json"


def _wheel(path: Path, payload: bytes = b"first", timestamp=(2000, 1, 1, 0, 0, 0)) -> None:
    info = zipfile.ZipInfo("chimera.py", date_time=timestamp)
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(info, payload)


class ReproducibleWheelTests(unittest.TestCase):
    def test_contract_pins_bounded_repeatability_context(self):
        contract = load_contract(CONTRACT)
        self.assertEqual(946684800, contract["source_date_epoch"])
        self.assertEqual(
            {"packaging": "26.4", "setuptools": "84.2.1", "wheel": "0.48.0"},
            contract["build_tools"],
        )
        self.assertEqual(2, len(set(contract["source_mtime_epochs"])))
        self.assertEqual(2, len(set(contract["python_hash_seeds"])))
        self.assertIn("--no-index", contract["pip_flags"])
        self.assertIn("--no-build-isolation", contract["pip_flags"])

    def test_pair_accepts_identical_distinct_wheels(self):
        with tempfile.TemporaryDirectory() as temporary:
            first = Path(temporary, "a", "chimera.whl")
            second = Path(temporary, "b", "chimera.whl")
            first.parent.mkdir()
            second.parent.mkdir()
            _wheel(first)
            _wheel(second)
            evidence = verify_pair(first, second, 946684800)
        self.assertEqual(hashlib_sha(first_payload=b"first"), evidence["sha256"])

    def test_pair_rejects_byte_drift(self):
        with tempfile.TemporaryDirectory() as temporary:
            first = Path(temporary, "a", "chimera.whl")
            second = Path(temporary, "b", "chimera.whl")
            first.parent.mkdir()
            second.parent.mkdir()
            _wheel(first, b"first")
            _wheel(second, b"other")
            with self.assertRaisesRegex(ReproducibilityError, "bytes differ"):
                verify_pair(first, second, 946684800)

    def test_pair_rejects_timestamp_drift(self):
        with tempfile.TemporaryDirectory() as temporary:
            first = Path(temporary, "a", "chimera.whl")
            second = Path(temporary, "b", "chimera.whl")
            first.parent.mkdir()
            second.parent.mkdir()
            _wheel(first)
            _wheel(second, timestamp=(2001, 1, 1, 0, 0, 0))
            with self.assertRaisesRegex(ReproducibilityError, "timestamps differ"):
                verify_pair(first, second, 946684800)

    def test_contract_rejects_boolean_schema_version(self):
        contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
        contract["schema_version"] = True
        with tempfile.TemporaryDirectory() as temporary:
            changed = Path(temporary, "contract.json")
            changed.write_text(json.dumps(contract), encoding="utf-8")
            with self.assertRaisesRegex(ReproducibilityError, "integer 1"):
                load_contract(changed)

    def test_contract_rejects_epoch_outside_zip_range(self):
        contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
        contract["source_date_epoch"] = 10**30
        with tempfile.TemporaryDirectory() as temporary:
            changed = Path(temporary, "contract.json")
            changed.write_text(json.dumps(contract), encoding="utf-8")
            with self.assertRaisesRegex(ReproducibilityError, "ZIP timestamp range"):
                load_contract(changed)

    def test_contract_rejects_unsafe_or_overlapping_source_names(self):
        original = json.loads(CONTRACT.read_text(encoding="utf-8"))
        cases = (("../README.md", "unsafe"), ("chimera", "overlap"))
        with tempfile.TemporaryDirectory() as temporary:
            for value, label in cases:
                with self.subTest(label=label):
                    contract = dict(original)
                    contract["source_files"] = [*original["source_files"], value]
                    changed = Path(temporary, f"{label}.json")
                    changed.write_text(json.dumps(contract), encoding="utf-8")
                    with self.assertRaisesRegex(ReproducibilityError, "safe top-level names"):
                        load_contract(changed)


def hashlib_sha(first_payload: bytes) -> str:
    import hashlib
    import io

    stream = io.BytesIO()
    info = zipfile.ZipInfo("chimera.py", date_time=(2000, 1, 1, 0, 0, 0))
    with zipfile.ZipFile(stream, "w") as archive:
        archive.writestr(info, first_payload)
    return hashlib.sha256(stream.getvalue()).hexdigest()


if __name__ == "__main__":
    unittest.main()
