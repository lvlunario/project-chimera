# Chimera five-minute engineering demo

## Outcome

In five minutes, show how Chimera turns a communications test input into a durable
requirement verdict, preserves the evidence behind PASS and FAIL, creates a portable
self-verifying handoff, and presents multiple completed runs through a read-only local
dashboard.

This is the shortest portfolio path through the product. The detailed operating and
release controls remain in the [project manual](MANUAL.md).

## Setup (before the five-minute walkthrough)

Use Python 3.11 or newer from a trusted development checkout:

```bash
git clone --branch magnum-opus/development https://github.com/lvlunario/project-chimera.git
cd project-chimera
python -m pip install .
```

The walkthrough uses only versioned synthetic fixtures and a new temporary directory.
It does not contact hardware, external services, or production data.

## Five-minute walkthrough

### 0:00–0:30 — Frame the engineering problem

Chimera separates three questions that are often blurred together:

1. Did the procedure execute correctly?
2. Did the measured condition satisfy its requirement?
3. Can another engineer reopen and audit the exact evidence without rerunning the work?

### 0:30–1:30 — Produce one PASS and one controlled FAIL

Create an isolated workspace, including the parent directory that will contain the two
completed runs:

```bash
CHIMERA_DEMO_ROOT="$(mktemp -d)"
mkdir -p "$CHIMERA_DEMO_ROOT/runs"

chimera verify-link examples/fixtures/link_margin_passed.csv \
  --threshold-db 3.0 \
  --output "$CHIMERA_DEMO_ROOT/runs/passing"

chimera verify-link examples/fixtures/link_margin_passed.csv \
  --threshold-db 3.0 \
  --fault-plan examples/fixtures/link_fault_plan.json \
  --output "$CHIMERA_DEMO_ROOT/runs/synthetic-failure" || test $? -eq 1
```

Expected: the first command exits 0 and prints `COM-LINK-001: pass`. The intentional
synthetic requirement failure exits 1 and prints `COM-LINK-001: fail`; exit 1 is the
expected product result, not a crashed procedure. Each run contains the request, journal,
immutable evidence, bindings, and canonical JSON/HTML report.

### 1:30–2:00 — Export and independently inspect the handoff

```bash
chimera export-link "$CHIMERA_DEMO_ROOT/runs/passing" \
  --output "$CHIMERA_DEMO_ROOT/passing.zip"
chimera inspect-link "$CHIMERA_DEMO_ROOT/passing.zip"
```

Expected: both commands print the same run ID and `COM-LINK-001: pass`. Inspection checks
the manifest, exact artifact identities, schemas, and cross-artifact agreement without
executing the original verification callbacks.

### 2:00–4:00 — Investigate the sealed runs

```bash
chimera serve-dashboard "$CHIMERA_DEMO_ROOT/runs" --port 8765
```

Open <http://127.0.0.1:8765/>. Do not substitute a remote bind address. Then:

1. Confirm the dashboard counts two validated runs: one PASS, one FAIL, and one Synthetic.
2. Open the FAIL run and trace `COM-LINK-001` from the 3.0 dB threshold to the retained
   2.0 dB failing sample and synthetic provenance.
3. Follow the evidence, bindings, canonical report, and handoff links. The views agree
   because they are projections of the same validated startup snapshot.
4. Press Tab as the first keyboard action, activate `Skip to run results`, and continue
   through the native links without a mouse or JavaScript.

Press Ctrl+C to stop the server. Restart it if you add a run: the dashboard deliberately
does not mutate or live-refresh its sealed startup snapshot.

### 4:00–5:00 — Tell the systems-engineering story

| Recruiter or sponsor question | Chimera evidence to show |
|---|---|
| How do you separate execution from acceptance? | A successful procedure can preserve a valid requirement FAIL. |
| How do you prevent a dashboard from redefining truth? | The UI opens only cross-validated canonical artifacts and never recalculates the threshold. |
| How can another engineer audit the result? | The deterministic ZIP manifest identifies every byte; `inspect-link` reopens the bundle independently. |
| How do you handle unsafe or inconsistent evidence? | Validation fails closed; invalid dashboard entries remain visible but receive no run route. |
| What engineering disciplines are demonstrated? | Requirements traceability, deterministic evidence, recovery boundaries, secure local presentation, automated QA, and release governance. |

## Trust and product boundaries

- The inputs are deterministic synthetic fixtures, not measured radio data or hardware
  validation. Do not use the demo as an operational result.
- Hashes and manifests prove byte identity and internal agreement, not authorship,
  acquisition authenticity, or measurement calibration.
- The dashboard is an IPv4-loopback, read-only GET prototype. It has no authentication,
  TLS, remote access, multi-user isolation, or production-server hardening.
- Chimera refuses existing or symbolic-link outputs rather than overwriting evidence.
  Choose a new temporary workspace for every walkthrough.
- Passing tests and demo evidence are engineering verification. They are not sponsor
  acceptance, release approval, deployment authorization, certification, penetration
  testing, or proof of vulnerability absence.
- The retained M4 candidate, phase decisions, and human acceptance authority are unchanged
  by running this walkthrough.

## Cleanup

After the dashboard is stopped and the artifacts are no longer needed, remove only the
temporary directory printed by this command:

```bash
printf '%s\n' "$CHIMERA_DEMO_ROOT"
```

Deleting evidence is intentionally left as an explicit operator decision. Never point a
recursive cleanup command at a checkout, home directory, or an unverified variable.
