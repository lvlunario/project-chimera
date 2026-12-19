# Contributing to Chimera

## Project status and scope

Chimera is a pre-alpha local engineering-verification prototype. Development happens on
`magnum-opus/development` through draft PR #1; `main` does not contain the current implementation.
Contributions should improve the bounded trusted-local-host product, its evidence contracts or its
documentation without implying release, deployment, certification or sponsor acceptance.

Read the [requirements](docs/REQUIREMENTS.md), [architecture decisions](docs/ARCHITECTURE.md),
[quality plan](docs/QUALITY.md) and [program record](docs/PROGRAM.md) before changing a contract.
Use the [security policy](SECURITY.md) for suspected vulnerabilities rather than publishing
exploit details in a normal issue.

## Development setup

Use Python 3.11 or newer from a clean checkout of the development branch:

```bash
git clone --branch magnum-opus/development https://github.com/lvlunario/project-chimera.git
cd project-chimera
python -m venv .venv
. .venv/bin/activate
python -m pip install --disable-pip-version-check "packaging==26.4" "setuptools==84.2.1" "wheel==0.48.0"
```

Chimera declares zero runtime dependencies. The pinned packages above are the reviewed build
toolchain used by release checks, not product dependencies. Browser tests use separate test-only
tooling documented in the [quality plan](docs/QUALITY.md).

## Change workflow

1. Start from the current published development head and inspect open issues and draft PR #1.
2. Work from one issue with explicit scope, acceptance criteria and exclusions. Create or update
   the issue before implementation when the gap is newly discovered.
3. Keep changes cohesive. Update requirements, architecture, operating guidance and dated program
   evidence when behavior or a governed boundary changes.
4. Add positive, negative and failure-path tests. A test count alone is not acceptance evidence.
5. Request an independent review for nontrivial architecture, security, release or evidence work.
6. Use a Conventional Commit such as `fix(operator): reject non-regular input`,
   `test(packaging): isolate concurrent wheel builds` or
   `docs(governance): add contribution and security policies`.
7. Publish only after the relevant local gate passes; inspect hosted push and PR jobs before
   closing the issue.

Do not combine unrelated cleanup with the issue-scoped increment. Preserve existing user changes,
avoid force-pushes and do not backdate records or fabricate observations.

## Verification

Run focused tests for the changed contract first, then the complete standard-library suite:

```bash
python -m unittest discover -s tests -v
python -O -m unittest discover -s tests -v
python -m compileall -q chimera examples tests
git diff --check
scripts/verify_clean_install.sh
python scripts/verify_reproducible_wheel.py
```

Changes to the dashboard must also pass the pinned headless-Chromium journey in the dedicated CI
job. Changes to workflows must update their permanent contract tests. Record actual commands,
environment, results and hosted run identities; local success does not predict hosted success.

## Traceability and evidence

- Every changed behavior maps to a declared requirement or a documented correction to an existing
  requirement. Tests and operator guidance identify that relationship.
- Strict schemas and versioned artifacts change intentionally. Do not make a parser permissive to
  preserve an invalid producer.
- Preserve failure evidence and known limitations. Do not relabel synthetic data, automated
  accessibility checks or static analysis as physical validation, human validation or certification.
- Never edit a retained candidate nomination or archive in place. Candidate-bound behavior changes
  require matching hosted evidence, rehearsal, archive and a separately retained superseding
  nomination before they can become the current engineering candidate.
- Do not commit secrets, personal data, credentials, private keys, production data or unapproved
  measured engineering data.

## Review and authority

Engineering implementation, automated verification and independent review are distinct from
product validation and sponsor acceptance. Leo retains P3/P4/P5, residual-risk, M4/M5, merge, tag,
release and deployment authority. A contribution, green check, review approval or period of
silence cannot exercise that authority.

External services, paid infrastructure, live hardware, destructive testing, data collection and
legal or privacy commitments require separate authorization before work begins.
