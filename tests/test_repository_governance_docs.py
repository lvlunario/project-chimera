"""Protect contribution and vulnerability-intake governance against drift."""
from pathlib import Path
import re
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
CONTRIBUTING = ROOT / "CONTRIBUTING.md"
SECURITY = ROOT / "SECURITY.md"
PROJECT = ROOT / "pyproject.toml"


class RepositoryGovernanceDocsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = README.read_text(encoding="utf-8")
        cls.contributing = CONTRIBUTING.read_text(encoding="utf-8")
        cls.security = SECURITY.read_text(encoding="utf-8")
        cls.contributing_flat = " ".join(cls.contributing.split())
        cls.security_flat = " ".join(cls.security.split())
        cls.security_lower = cls.security_flat.lower()
        cls.project = tomllib.loads(PROJECT.read_text(encoding="utf-8"))["project"]

    def test_readme_links_each_policy_once_from_primary_navigation(self):
        for link in (
            "[Contributing guide](CONTRIBUTING.md)",
            "[Security policy](SECURITY.md)",
        ):
            with self.subTest(link=link):
                self.assertEqual(self.readme.count(link), 1)
                self.assertLess(self.readme.index(link), self.readme.index("## Progress snapshot"))

    def test_stable_contribution_sections_are_present_once(self):
        for heading in (
            "## Project status and scope",
            "## Development setup",
            "## Change workflow",
            "## Verification",
            "## Traceability and evidence",
            "## Review and authority",
        ):
            with self.subTest(heading=heading):
                self.assertEqual(self.contributing.count(heading), 1)

    def test_stable_security_sections_are_present_once(self):
        for heading in (
            "## Supported versions",
            "## Reporting a vulnerability",
            "## What to include privately",
            "## Response and coordinated disclosure",
            "## Security boundaries and known limitations",
            "## Authority and non-claims",
        ):
            with self.subTest(heading=heading):
                self.assertEqual(self.security.count(heading), 1)

    def test_all_local_policy_links_resolve_inside_repository(self):
        for document, text in ((CONTRIBUTING, self.contributing), (SECURITY, self.security)):
            for target in re.findall(r"\[[^]]+\]\(([^)]+)\)", text):
                if target.startswith(("https://", "http://", "mailto:", "#")):
                    continue
                relative = Path(target.split("#", 1)[0])
                path = document.parent
                with self.subTest(document=document.name, target=target):
                    self.assertFalse(relative.is_absolute())
                    self.assertNotIn("..", relative.parts)
                    for component in relative.parts:
                        path /= component
                        self.assertFalse(path.is_symlink())
                    resolved = path.resolve()
                    self.assertTrue(resolved.is_relative_to(ROOT))
                    self.assertTrue(resolved.is_file())

    def test_contribution_commands_match_supported_gate(self):
        self.assertIn(
            'python -m pip install --disable-pip-version-check '
            '"packaging==26.4" "setuptools==84.2.1" "wheel==0.48.0"',
            self.contributing,
        )
        self.assertNotIn("--disable-pip-version-check +", self.contributing)
        for command in (
            "python -m unittest discover -s tests -v",
            "python -O -m unittest discover -s tests -v",
            "python -m compileall -q chimera examples tests",
            "git diff --check",
            "scripts/verify_clean_install.sh",
            "python scripts/verify_reproducible_wheel.py",
        ):
            with self.subTest(command=command):
                self.assertIn(command, self.contributing)
        self.assertEqual(">=3.11", self.project["requires-python"])
        self.assertEqual([], self.project["dependencies"])
        self.assertIn("Python 3.11 or newer", self.contributing)
        self.assertIn("zero runtime dependencies", self.contributing)

    def test_retained_evidence_and_sponsor_authority_are_separate(self):
        for text in (
            "Never edit a retained candidate nomination or archive in place",
            "separately retained superseding nomination",
            "Leo retains P3/P4/P5, residual-risk, M4/M5, merge, tag, release and deployment authority",
            "cannot exercise that authority",
        ):
            with self.subTest(text=text):
                self.assertIn(text, self.contributing_flat)

    def test_security_metadata_and_safe_intake_are_explicit(self):
        self.assertEqual("0.1.0.dev0", self.project["version"])
        self.assertIn("Development Status :: 2 - Pre-Alpha", self.project["classifiers"])
        for text in (
            "No released version is currently supported",
            "0.1.0.dev0",
            "pre-alpha evaluation software",
            "security/advisories/new",
            "does not assert that GitHub private vulnerability reporting is enabled",
            "open a minimal",
            "requests a private contact channel",
            "Do not post private contact details",
            "Do not include technical details until a private channel has been agreed",
            "no guaranteed response or remediation SLA",
            "best-effort acknowledgement",
        ):
            with self.subTest(text=text):
                self.assertIn(text, self.security_flat)

    def test_security_boundaries_and_nonclaims_are_explicit(self):
        for text in (
            "trusted local host",
            "IPv4 loopback",
            "no authentication, TLS, remote-access control or multi-user isolation",
            "no secrets or personal data",
            "without sandboxing, timeout or cancellation",
            "Artifacts are unsigned",
            "not penetration testing, proof of vulnerability absence or security certification",
            "does not enable a private-reporting feature",
            "P3/P4/P5, M4/M5, sponsor acceptance, merge, tag, release and deployment authority",
        ):
            with self.subTest(text=text):
                self.assertIn(text.lower(), self.security_lower)

    def test_unambiguous_security_overclaims_are_absent(self):
        for phrase in (
            "chimera is secure",
            "vulnerability-free",
            "security certified",
            "production supported",
            "private vulnerability reporting is enabled for this repository",
            "guaranteed confidentiality",
            "guaranteed response within",
            "bug bounty is available",
        ):
            with self.subTest(phrase=phrase):
                self.assertNotIn(phrase, self.security_lower)


if __name__ == "__main__":
    unittest.main()
