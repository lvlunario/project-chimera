# Chimera project manual

## Database ownership guard (Linux prerequisite)

Implemented September 16: `DatabaseOwnership` protects an existing local database
inode with a nonblocking, cooperative process-lifetime lock. It does not journal,
execute, resume or recover tasks. P1 runners and `EvidenceStore` do not automatically
acquire it. Future journal/recovery entry points must integrate it before RECOVER-005
can be accepted end to end. Current support: Linux, local filesystem, one owning
context/thread; no network filesystems or cross-thread transfer/fork during acquisition.

```python
from chimera import DatabaseOwnership, EvidenceStore

with EvidenceStore("evidence.sqlite"):
    pass  # Initialize the database first, without running tasks.
with DatabaseOwnership("evidence.sqlite") as owner:
    owner.check()
    # Future journal transitions/callbacks must remain inside this lifetime.
```

Another guard on the same file raises `OwnershipBusy` immediately, even after a
SQLite transaction or connection closes. Normal exit, exceptions and process death
release ownership. Fork children drop their inherited guard descriptors without
unlocking the parent; descriptors do not survive exec. Child code must acquire its
own guard before use. No PID file, clock deadline or stale-lock deletion is used.
Missing paths are not created; filesystem errors propagate. Non-Linux acquisition
raises `OwnershipError` without preventing import/use of the existing P1 APIs.

Use a trusted directory, stable path and no hardlinks. Symlink aliases contend on
the same inode. **Never replace, rename, unlink or hardlink a database while in use.**
`check()` detects identity changes at checkpoints, not hostile changes between
checks. Advisory locks do not stop uncooperative programs, SQLite writes, or trusted
callbacks that bypass the guard. This is not schema validation or security isolation.

Run `python -m examples.ownership_demo` on Linux. Expected: two PASS lines showing
second-owner refusal after SQLite close and acquisition after release. The temporary
database is removed. Unit/independent QA tests additionally kill a synthetic owning
process and prove a new owner can acquire the file; no hardware is accessed.

Teaching note for Leo: a SQLite write lock protects a transaction, not the time
spent performing a check between transactions. The lifetime guard fills that gap.
Predict whether finishing a database write should permit a second recovery operator
to act while the original check is still running: no. It still cannot tell us what
an interrupted task did; the later journal/recovery sections show how Chimera records
that uncertainty and refuses an unsafe retry.

## Immutable completed-evidence storage

Implemented September 16 as the first P2 slice; the separate journal, bounded resume and
completed-evidence handoff are documented later in this manual.
Run `python -m examples.storage_demo` from the development checkout. Expected:
original failed verdict preserved after reopen, identical save acknowledged,
check invoked once, temporary database removed. This is synthetic evidence.

To retain an artifact pair locally after trusted task execution:

```python
from chimera import EvidenceStore, RequirementBindings, Task, run_with_evidence

evidence = run_with_evidence([Task("link-check", lambda: False)])
bindings = RequirementBindings.from_mapping({"COM-LINK-001": "link-check"})
with EvidenceStore("evidence.sqlite") as store:
    store.save(evidence, bindings)
with EvidenceStore("evidence.sqlite") as store:
    reopened_run, reopened_bindings = store.load(
        evidence.to_dict()["run_id"], bindings.sha256)
```

Save the run ID and binding digest for explicit selection. Missing associations
raise KeyError; changed same-ID evidence raises StorageConflict; malformed schema
or content raises StorageError. SQLite errors propagate, including busy/unavailable
storage. Do not automatically rerun tasks or retry a failed COMMIT: close/reopen and
inspect whether the association is durable first. CLI SQLite input/output is not
implemented; the existing CLI still writes JSON. No recovery or partial-run API exists.
Use local files and trusted completed snapshots, not network filesystems, secrets,
or production hardware data. Hashes are not proof of approval/authenticity.

Leo's exercise: predict whether reopening a stored False check calls the check
again (it must not), then run/observe the demo and explain why the verdict stays fail.
This demonstrates storage verification, not full P2 validation or acceptance.

## How to use this manual
The README is the short entry point. This versioned Markdown manual is the living
source of truth, so documentation changes can be reviewed with code in a PR.
Use a PDF/Word snapshot only when an export is requested; do not maintain a second
editable master that drifts from the repository.

Read in this order:
1. [Program](PROGRAM.md): who it serves and how work is managed.
2. [Roadmap](ROADMAP.md): prototype journey, deadlines and your phase gates.
3. [Architecture](ARCHITECTURE.md): decisions and system behavior.
4. [Requirements](REQUIREMENTS.md): what must be true and how it is tested.
5. [Quality plan](QUALITY.md): independent checks and release evidence.
6. [Kickoff review](reviews/2026-09-12-kickoff.md): current concept and open decisions.
7. [Daily logs](daily/): changes, experiments, results and next steps.

## Phase learning guide
| Phase | Question you should be able to answer | Review exercise |
|---|---|---|
| P0 Concept | Who uses this, and what problem does it solve? | Walk through one test session and its required output |
| P1 Core | How do dependencies and failures affect execution? | Predict which tasks run after a check fails |
| P2 Persistence | What survives a restart, and what must not run twice? | Compare an interrupted run with a completed one |
| P3 Adapters | Which data is valid and what do units mean? | Inspect good, malformed and missing-data fixtures |
| P4 Evidence | Why does this report justify its verdict? | Trace one requirement to input, test and result |
| P5 Operator UI | Can a new engineer complete the workflow? | Execute the operator acceptance script |
| P6 AI (stretch) | What can the AI suggest, and what remains deterministic? | Compare a suggestion with verified evidence |
| P7 Release | Can someone reproduce the result without the author? | Follow clean-install instructions and review limitations |

Each implementation iteration adds a short teaching note: problem, approach, why,
test evidence, alternative considered, and one question or exercise for Leo.
Document commands and expected output once the feature exists; mark future instructions
as planned. Do not imply that an unimplemented feature can be run.

## Reviews and participation
Daily asynchronous briefings accompany the existing morning/afternoon/evening
development sessions. Evening briefing consolidates the day. Read/reply when available.
Weekly concept/demo review: Monday morning, approximately 8 AM Manila, starting Sep 14.
Allow roughly 25–30 minutes of your time. These are review sessions in ChatGPT,
not booked calendar calls or meetings with hired personnel.

Agenda: outcome and demo (5 min), one concept (10 min), quality/schedule risks (5 min),
your questions and decisions (10 min). Attach reading links and a reproducible demo
when available. Save a review packet under docs/reviews/YYYY-MM-DD.md.
Record actual replies afterward as minutes, with decisions, owner and due date.
A delivered agenda is not a completed meeting.

Trigger an additional concept discussion when interfaces, scope, cost, critical
acceptance criteria or milestone forecasts change. Give a recommendation and impact.
Routine authorized engineering continues while feedback is pending; keep dependent
scope choices reversible. Never mark a gate accepted without Leo's response.

## Decision and change record
For each decision: ID, question, options, recommendation, rationale, impact on scope/
date/quality, owner, requested-by date, status, actual response and related issue/PR.
Use architecture decision records for technical choices, and review minutes for
product decisions. Supersede records explicitly rather than deleting their history.

## Prototype operator/developer chapters
Current runnable instructions begin in the README. This manual now includes installation,
CLI/evidence contracts, persisted-run recovery, communications CSV/fault exercises, report
and handoff interpretation, and the local dashboard walkthrough. Release troubleshooting
and extension guidance remain for the November 28 candidate.

## Completed-run evidence v1

Implemented in P1; not a persistent runner or release-complete evidence bundle.
From the repository root on Python 3.11+:

```bash
python -m unittest discover -s tests -v
python -m examples.evidence_demo
```

The synthetic demo writes a temporary JSON file, reloads it and checks exact snapshot
equality. It shows health/ingest succeeded, link-check failed and report blocked.
The temporary file is removed on exit. No hardware or network is contacted.

### Python API and retaining a file

```python
from pathlib import Path
from chimera import RunEvidence, Task, run_with_evidence

evidence = run_with_evidence([
    Task("measure", lambda: {"source": "synthetic", "margin_db": 2.0}),
])
path = Path("run.json")
with path.open("x", encoding="utf-8") as stream:
    stream.write(evidence.to_json())
reopened = RunEvidence.from_json(path.read_text(encoding="utf-8"))
assert reopened == evidence
print(reopened.to_dict()["tasks"])
```

Exclusive `x` mode refuses to overwrite existing evidence. Choose a new filename
for another run. This caller-managed write is not atomic or crash-safe; disk failure
can leave a partial file, which must not be treated as a successful durable save.

Schema version 1 has exactly `schema_version`, `run_id`, `started_at`, `finished_at`
and `tasks`. Each task records `task_id`, `status`, `value`, `error`, `dependencies`.
Task order preserves execution order. Start/finish timestamps are UTC, run IDs are
UUIDs, and new runs are intentionally not byte-identical. Scheduling is deterministic;
arbitrary task behavior, wall-clock timestamps and IDs are not.

Task status is `succeeded`, `failed` or `blocked`. A successful callable may return
`False` or `None`; success means no exception, not a requirement pass verdict.
Failed/blocked tasks have an error and null value. Dependency failures must agree
with blocked status. The separate [requirement verdict API](#requirement-verdicts)
now classifies explicitly bound boolean checks without changing this schema.

Values may contain only finite JSON primitives, lists and string-key dictionaries.
Unsupported values or malformed evidence raise `EvidenceError`; graph errors and
interrupts propagate. Values are copied at completion, not at each task return.
An evidence-encoding failure happens after tasks ran: do not automatically retry,
because actions may have side effects. There is no partial-run recovery yet.

Do not place secrets or personal data in task outputs/errors: snapshots retain both,
without automatic redaction. Do not commit real operational evidence without review.
Validation checks consistency, not authenticity; someone can edit a JSON file.
No schema migration, input hashes, code/config provenance, requirement mapping,
storage service, timeout, sandbox or resource-limited untrusted-file parser is provided.

### Teaching note for Leo

The saved snapshot is the test record; executing the procedure again is a new run.
Separating the two lets another engineer inspect an outcome without repeating actions.
We reject unsupported values instead of turning them into text because a description
of an object is not necessarily enough to reconstruct its measurement.

Exercise: after loading the demo's evidence, explain why `report: blocked` is not a
failed measurement, and why a successfully saved file does not establish crash recovery.
See [architecture decision 0002](ARCHITECTURE.md#decision-0002-strict-completed-run-json-snapshots).

## Requirement verdicts

Implemented Python API: `assess_requirements(evidence, bindings)`. Bindings map each
selected requirement ID to its trusted boolean-check task ID. They may be supplied as a
mapping or a strict, versioned `RequirementBindings` artifact. This is an explicit caller
contract, not automatic discovery or validation of the requirement definition.
From a trusted checkout, run `python -m examples.verdict_demo`.

Expected: `link-check` and `handoff` execute successfully, COM-LINK-001 is `fail`,
CONTROL is `pass`, INVALID is `error`, and BLOCKED/MISSING are `not_evaluated`.
The demo saves/reopens evidence in a temporary directory and confirms an identical
assessment using the same bindings. It removes the file on exit. Measurements and
the 3 dB threshold are hard-coded synthetic examples, not a CSV or radio adapter.

```python
from chimera import RequirementBindings, Task, assess_requirements, run_with_evidence

evidence = run_with_evidence([Task("check", lambda: 2.0 >= 3.0)])
bindings = RequirementBindings.from_mapping({"COM-LINK-001": "check"})
reopened = RequirementBindings.from_json(bindings.to_json())
assessment = assess_requirements(evidence, reopened)
print(assessment.outcomes[0].verdict)  # fail
print(assessment.all_passed)          # False
print(assessment.bindings_sha256 == bindings.sha256)  # True
```

| Recorded task outcome | Requirement verdict |
|---|---|
| succeeded, exact boolean True | pass |
| succeeded, exact boolean False | fail |
| succeeded, any other value; or failed execution | error |
| blocked; or selected task absent | not_evaluated |

Strings, numbers (including 0/1), null and containers never count as boolean checks.
Empty bindings never establish all_passed. Results are immutable and sorted by
requirement ID, carrying the run ID, task ID and a reason. all_passed covers only
the supplied selection, not every product requirement or phase acceptance.

Schema-v1 evidence and CLI exit codes are unchanged. An `emit` of False still exits
0 because the CLI reports task execution, NOT requirement acceptance. Use this API
and explicit bindings to interpret it. A future operator verdict exit policy is
separate integration work. The original synthetic `fail` operation still represents
an execution error, not this new boolean requirement-failure model.

Bindings can now be serialized separately and identified by canonical SHA-256 content.
They are deliberately not inserted into completed-run schema v1. Retain both artifacts to
reproduce an assessment. The digest does not authenticate or approve a mapping. No input
hashes, procedure/configuration identity, versioned requirement definition, signatures or
full provenance are claimed. Do not use this classification alone as physical verification
or release acceptance.

Teaching exercise: why should a report/handoff task run after a False check, but
remain blocked after that check raises an exception? The first has a finding to
explain; the second lacks a valid check result. See architecture decision 0005.

## Installation

### P1 approval controls

Run `python -m examples.approval_demo` from a trusted repository checkout to check
passing, execution-error, no-overwrite, invalid-graph, requirement-failure and replay
controls. Six `PASS:` lines are expected. The demo uses temporary synthetic artifacts
and removes them; it does not establish PM acceptance or crash recovery. Follow the
[P1 packet](reviews/2026-09-15-p1.md) for verification/validation and decision instructions.

### Package installation

The development package requires Python 3.11 or newer and has no third-party runtime
dependencies. From a trusted checkout:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install .
chimera-demo
```

The installed demo must show `link-check: failed` and `report: blocked`; both are
intentional synthetic outcomes. The distribution version is `0.1.0.dev0`, meaning
development build—not a supported release. Nothing is uploaded to a package index.

Maintainers can exercise the stricter integration path:

```bash
scripts/verify_clean_install.sh
```

It copies only packaging inputs to a temporary directory, builds one wheel with the
current interpreter/build backend, installs it without dependencies or index access
into a new virtual environment, then changes outside the repository. It verifies
distribution metadata, confirms `chimera` came from that environment, exercises the
public evidence API, checks the console demo, and runs the installed declarative CLI
through evidence reload. A trap removes temporary files.
The offline build step requires Python 3.11+ and local setuptools 77+; the script
checks both first and reports a direct error when the prerequisite is unavailable.

### Versioned installed-runtime surface

The clean-install control also verifies the built wheel against
[`runtime-surface-v1.json`](runtime-surface-v1.json). The contract fixes the one packaged
namespace, 18 Python module files, two console commands, zero package data, zero runtime
dependencies and the ordered public `chimera.__all__` surface. A standard-library verifier
rejects unsafe or symbolic ZIP members, missing or extra files, changed metadata or entry
points, non-pure tags, and incomplete or incorrect `RECORD` hashes and sizes. The installed
environment independently rediscovers the modules, entry points and public names.

This is an allowlist and packaging-drift control. It does not promise semantic-version API
stability, universal byte-for-byte reproducible wheels, build provenance, signing, attestation,
malicious-builder resistance or dependency-vulnerability analysis. The contract must change
through review when an intentional installed surface changes; passing it does not authorize a
release.

This check does not prove every platform or declared interpreter works. Python 3.11
and 3.12 CI is verified for the commits cited below; new commits need their own evidence.
The first local run used Linux/Python 3.12.14. It also
does not sign the wheel, publish a release,
or protect against a malicious checkout/build backend.

### Same-toolchain wheel repeatability

Maintainers can run the bounded paired-build control after installing the exact build-tool
versions declared in [`reproducible-wheel-v1.json`](reproducible-wheel-v1.json):

```bash
python scripts/verify_reproducible_wheel.py
```

The control copies only the declared packaging inputs into two temporary roots, proves their
bytes match, deliberately assigns different source mtimes and Python hash seeds, and builds in
separate processes and output directories. Both builds fix `SOURCE_DATE_EPOCH`, locale,
timezone and umask; use the same interpreter and exact `packaging`, `setuptools` and `wheel`
versions; and permit no index, dependency, cache or isolated-build resolution. Each output must
independently match the installed-runtime contract before the verifier compares its filename,
size, SHA-256 and complete bytes. Every wheel member must carry the fixed epoch timestamp.

This proves the contract's narrow `same-source-same-host-interpreter-pinned-toolchain` claim.
It does not prove equality across operating systems, architectures, Python patch versions,
different build tools or future runner images. It creates no provenance, signature, attestation,
SBOM, dependency audit or malicious-builder defense, and it does not make the earlier network
installation of the pinned tools hermetic or authentic. No wheel is retained or published.

### Teaching note for Leo

A source test answers “does the code work here?” A clean wheel install answers a
different question: “did we package all required code and entry points so another
environment can run it?” Changing directories after installation is the key guard;
otherwise Python might quietly load the checkout and conceal a broken package.

Exercise: if unit tests pass but `chimera-demo` is absent after installation, which
gate failed—core execution or packaging—and why should P1 remain open?

## Continuous integration

The GitHub Actions `test` workflow is intended to run two independent Linux jobs:
Python 3.11 and Python 3.12. Each runs the full regression suite, the paired wheel-repeatability
control and the isolated wheel-install verification. The workflow never deploys, uploads or
publishes Chimera.

Both the Python matrix and Chromium journey use the explicit `ubuntu-24.04` runner generation;
CodeQL uses the same generation in its separate workflow. A repository regression requires both
standard-workflow jobs to retain that label and rejects the moving `ubuntu-latest` alias. This
prevents an unreviewed major-generation migration, not in-place image updates: GitHub-hosted
Ubuntu 24.04, Python downloads and network-installed tools remain mutable external inputs.

The repository grants only read access. Checkout credentials are not retained, jobs
time out after ten minutes, and newer work on the same branch cancels obsolete work.
Official checkout and Python-setup actions are pinned to exact commits rather than
floating tags. The preparation step downloads setuptools/wheel from the package
index; CI therefore still depends on GitHub runners, those action commits and PyPI.

The current reviewed pins are `actions/checkout` v5.1.0 at
`fbc6f3992d24b796d5a048ff273f7fcc4a7b6c09` and `actions/setup-python` v6.3.0 at
`ece7cb06caefa5fff74198d8649806c4678c61a1`. Both exact upstream `action.yml` files declare
the Node 24 action runtime. A repository regression rejects a floating, shortened, unknown or
unreviewed `uses` reference and confirms that checkout credentials remain disabled. This
removes dependence on runner coercion for these two actions; it does not make the hosted
runner image or package-index downloads reproducible.

A workflow file in the repository is only a test plan. A CI claim requires an actual
completed run for the relevant commit, both matrix jobs green, and inspected logs
showing the regression and clean-install steps executed.

First verified hosted evidence: [run 34744334003](https://github.com/lvlunario/project-chimera/actions/runs/34744334003)
on development commit `35f3558d`, September 13, 2026. Python 3.11 and 3.12 jobs both
completed successfully; inspected logs show 31 tests and the clean-install proof in
each. Treat later commits as unverified until their own required checks complete.

Latest CLI integration evidence: [run 34753672209](https://github.com/lvlunario/project-chimera/actions/runs/34753672209)
on development head `1ea07c7e`. Both jobs passed 49 tests and installed CLI/evidence
verification. The earlier failed mode-publication run is recorded in the daily log.

### Teaching note for Leo

The matrix checks compatibility, not just repetition: identical code runs under two
Python interpreters on fresh machines. A local pass on 3.12 cannot prove 3.11 works.
Pinning Actions makes the automation code reviewable; it does not eliminate the need
to review and periodically update those dependencies.

## Declarative workflow CLI

After installation, run the bounded synthetic example from a trusted checkout:

```bash
chimera run examples/workflow.json --evidence run.json
echo $?
```

The example prints health/ingest as succeeded, link-check as failed and report as
blocked. It exits 1 and still creates `run.json`; inspect that file with the evidence
API described above. Choose a new output name for every run because Chimera refuses
to replace an existing file.

Workflow schema version 1 contains exactly `schema_version` and `tasks`. Every task
has an `id`, `operation`, optional `dependencies`, and one operation-specific field:

```json
{
  "schema_version": 1,
  "tasks": [
    {"id": "ingest", "operation": "emit", "value": {"source": "synthetic"}},
    {"id": "check", "operation": "fail", "message": "synthetic threshold miss", "dependencies": ["ingest"]}
  ]
}
```

`emit` returns its finite JSON `value`. `fail` records its nonempty `message` as an
expected task failure. No field can import code, invoke a shell, contact a URL or name
an arbitrary callable. Input must resolve to a regular file, be UTF-8 and be at most one MiB,
with at most 1,000 tasks and 1,000 dependencies per task. Chimera classifies the opened
descriptor before its bounded read: tested directories, devices and unwritten FIFOs return exit 2
without run evidence, while a symbolic link to a regular file remains supported. IDs use letters,
digits, dot, underscore or
hyphen, start alphanumerically, and are at most 128 characters. Duplicate keys/IDs/
dependencies, unknown fields/operations, malformed graphs and non-finite numbers fail
before a completed record is written.

Exit codes:

- 0: completed and every task succeeded.
- 1: completed with at least one failed or blocked task; evidence was written.
- 2: invalid workflow, invalid dependency graph or command usage; no run evidence.
- 3: evidence output exists or cannot be created.

These codes distinguish “the verification ran and found trouble” from “the procedure
could not be established.” Current operations are synthetic and side-effect-free.
Future measured-data and fault-injection adapters require their own schemas and safety
review. The one-MiB and opened-descriptor controls reduce accidental resource use and the tested
local non-regular-input blocking path; they are not a general I/O deadline, hostile-filesystem
defense or hostile-input sandbox. The evidence write is exclusive, not crash-safe or a P2 durable
journal.

### Teaching note for Leo

A workflow file is treated as data, never as a program. This keeps review simple:
operators can see the complete set of allowed effects from the schema. Exit 1 still
produces evidence because a failed check is a valid, important test outcome; exit 2
means Chimera could not safely start that test at all.

Exercise: explain why a missing dependency should produce exit 2 with no evidence,
while a deliberate `fail` task should produce exit 1 and a preserved record.

## Durable storage and interrupted-run inspection

The [P2 contract](STORAGE.md) defines atomic run/binding storage, per-task journaling,
conservative recovery and negative tests ([issue #12](https://github.com/lvlunario/project-chimera/issues/12)).
Completed artifact storage, the separate per-task journal and bounded pending-only resume
are implemented. Existing P1 CLI/API behavior is unchanged. Task-transition and final-run
commit reconciliation are implemented. Completed journals can now be exported into
existing schema-v1 evidence. The first strict communications CSV slice is implemented;
failing-sample/report integration and the P2 approval packet are also implemented. Personal
walkthroughs and final acceptance remain separate.

After an interruption, a running task has an uncertain outcome; missing evidence is
not proof the action never happened. Recovery defaults to attention rather than automatic
repetition. On Linux, run:

```bash
python -m examples.journal_demo
```

Expected output reports one performed effect, a `needs_attention` run, a `running`
(unknown-outcome) task and zero recovery callback invocations. The temporary database
and effect marker are removed. The fixture deliberately kills a child process; it does
not kill the demo or contact hardware/network services.

Developer API: construct `JournalTask(id, action, operation_id, dependencies)`, then call
`run_journaled(path, tasks)`. `operation_id` is required provenance supplied by trusted
code; it is not an authenticated code hash. Use `JournalPlan.from_tasks` and
`inspect_interrupted(path, run_id, plan)` to inspect only. Inspection accepts no callbacks.

### Pending-only restart exercise

On Linux, run:

```bash
python -m examples.resume_demo
```

The synthetic child process dies after committing the first task's successful result but
before starting the second. A new process preserves the first result, invokes only the
pending second task and completes the same run. The demo uses a private test-only fault
injection point to make the crash boundary deterministic; no hardware/network is contacted.

Use `resume_journaled(path, run_id, tasks)` with the identical task IDs, dependencies and
operation IDs. The function holds exclusive ownership, revalidates all durable content and
never calls terminal tasks. It returns an already completed run without callbacks. If any
task is `running`, resume refuses the entire run and persists `needs_attention`; it does
not run otherwise independent pending tasks. The caller must investigate/reconcile that
unknown effect rather than relabel or repeat it.

Teaching exercise: compare two crashes. If task A is durably succeeded and task B is
pending, B may resume. If A is running, neither A nor B may execute. Explain why B's
independence cannot make A's unknown external effect safe to ignore.

Teaching note for Leo: Chimera writes “this task started” before allowing the effect.
If the process dies afterward, it refuses to infer whether the effect finished. That is
less convenient than retrying, but avoids silently performing an action twice. Pending-only
resume is now implemented; unknown running work remains deliberately non-resumable.

### Ambiguous commit exercise

On Linux, run:

```bash
python -m examples.commit_recovery_demo
```

The synthetic connection reports an error after the first task's terminal COMMIT. Chimera
discards that connection, reopens the existing database under the same owner, validates the
whole journal and continues only because the exact state and canonical result match. Expected
output reports one `measure` callback, one `report` callback and a completed run.

If reopen instead finds `running` after the callback returned, Chimera records
`needs_attention`, stops later work and raises `JournalCommitUncertain`. If the database
cannot be reopened and validated, it raises `JournalStorageUnavailable` without claiming
that attention was saved. This is local synthetic fault injection, not power-loss evidence.

Teaching note for Leo: an error message cannot tell us which side of COMMIT occurred. The
durable row can. Comparing the entire intended record lets Chimera accept a commit that did
happen without ever repeating the engineering action that produced it.

### Completed journal evidence handoff

On Linux, run:

```bash
python -m examples.journal_export_demo
```

The demonstration runs one synthetic link-margin check, exports the completed journal as
schema-v1 `RunEvidence`, saves/reopens it through `EvidenceStore`, and evaluates its
requirement verdict. Expected output shows the same run ID, a failed requirement, and
exactly one callback invocation even though the evidence is reopened and assessed.

Developer API: call `export_journal_evidence(path, run_id, plan)` with the exact
`JournalPlan`. Export opens only an existing journal, validates all rows in one read
transaction, and refuses running, needs-attention, commit-conflicted, wrong-plan or corrupt
runs. It never accepts callbacks. Missing paths remain missing rather than being initialized.

Teaching note for Leo: a journal is the execution record; schema-v1 evidence is the portable
handoff. Chimera copies only a fully completed, internally consistent run. The current
handoff does not atomically join the two databases, and schema v1 does not preserve the
operation IDs or plan digest after conversion—those provenance fields require a future
versioned evidence contract rather than a silent format change.

### Communications link CSV ingestion

Run the first bounded communications-data vertical:

```bash
python -m examples.link_csv_demo
```

The included synthetic fixture has exactly two columns:

```text
timestamp_utc,link_margin_db
2026-09-21T00:00:00+00:00,4.5
2026-09-21T00:00:01+00:00,2.0
2026-09-21T00:00:02+00:00,3.8
```

Expected output identifies the exact bytes by SHA-256, completes and reopens the durable
journal/evidence handoff, reports `COM-LINK-001: fail`, preserves the one failing sample,
and shows ingestion/check/report callback counts of one. It also proves the passing fixture
passes and the malformed fixture is rejected. The 2.0 dB minimum is valid data below the
3.0 dB threshold; it is a requirement failure, not a software error.

CSV contract: UTF-8 without BOM; exact header `timestamp_utc,link_margin_db`; 1–10,000
samples; at most 1 MiB; UTC timestamps in `YYYY-MM-DDTHH:MM:SS[.ffffff](Z|+00:00)` form
that strictly increase; margin values are finite, unpadded ASCII-decimal/scientific values
in dB. `identify_link_csv` hashes the exact source bytes.
`load_link_csv(..., expected_sha256=digest)` refuses a changed file before using its
values. `link_margin_passes` uses exact decimal comparison and returns an exact boolean
only from validated telemetry. `evaluate_link_margin` returns a canonical schema-v1
`LinkMarginReport`; `to_json()` is stable and `from_json()` validates and reopens it
without reading the source file.

Malformed timestamps/columns/numbers fail ingestion and block the requirement check and
report, so the verdict is `not_evaluated`, never PASS or threshold FAIL. A valid Boolean
FAIL does not block the report: task execution succeeded even though the requirement did
not. The report records input identity, exact configuration/verdict and every failing
sample; it does not copy all source rows, authenticate the producer, sign the artifact,
or support live/streaming radios.

Teaching note for Leo: a hash answers “are these exactly the same input bytes?” It does
not answer “did a trusted instrument produce them?” Keeping the Boolean verdict separate
from the report also means an investigation view cannot quietly redefine pass/fail.
Signed acquisition provenance and general human-readable reports are later boundaries.

### P2 approval candidate

Run the combined durable-execution verification controls:

```bash
python -m examples.p2_approval_demo
```

Expected: four `PASS P2-*` lines covering the communications evidence handoff,
callback-free journal export, pending-only restart and refusal to retry an outcome-unknown
task. The final line states that PM verification/validation remains pending. The command
uses temporary local databases and fixtures and leaves no product data behind.

Follow the [P2 approval packet](reviews/2026-09-22-p2.md) for the 20–30 minute walkthrough,
expected observations, evidence links, known limits and decision record. Passing this
command establishes reproducible engineering controls; it cannot record Leo's validation
judgment or approve the phase automatically.

### Deterministic synthetic fault exercise

```bash
python -m examples.fault_demo
```

Expected: the source passes at 3.0 dB; a plan replaces sample 2 with 2.0 dB; the derived
data fails COM-LINK-001 and retains one failing sample after durable save/reopen. Repeating
the plan produces identical derived bytes. Fault/check/report callbacks each execute once;
reopening evidence executes none. Only temporary local databases are created and removed.

The reference plan is `examples/fixtures/link_fault_plan.json`:

```json
{"schema_version":1,"model":"sample-replacement-v1","replacements":[{"sample_index":2,"link_margin_db":"2.0"}]}
```

Python API: `FaultPlan.from_json(text)`, `inject_link_csv(source_bytes, plan,
expected_sha256=digest)` and `fault_manifest(source_bytes, plan, expected_sha256=digest)`.
`parse_link_csv(bytes)` applies the same strict ingestion rules as `load_link_csv(path)`.
Injection returns bytes without writing a file. Preserve the manifest alongside derived
data: it contains synthetic=true, procedure version, full plan/digest and source/derived
identities. The demo journals it, binds the Boolean check separately, and verifies that
the report refers to the derived hash. No existing CLI JSON operations were expanded.

Plans are at most 65,536 UTF-8 bytes, contain at most 1,000 unique replacements, and use
one-based sample indices in 1..10,000 that must exist in the actual source. Values are
finite ASCII-decimal strings of at most 128 characters. Unknown fields/versions, duplicates,
invalid/changed source and out-of-range targets fail explicitly. Derived CSV still must
fit the 1 MiB/10,000-row ingestion bounds. Empty replacement lists are controls; output
formatting is canonical UTF-8/LF, so even an empty plan may change a source-byte digest.

Teaching note for Leo: a controlled 2.0 dB replacement proves the software detects that
known defect. It does not prove a radio would behave that way. Keeping the original and
derived hashes distinct prevents synthetic data from being presented as untouched input.
The hash is not a signature; full input bundling and build provenance remain later work.
Next exercise (optional, not an approval request): predict the verdict if the replacement
is exactly 3.0 dB, then change the plan in a local copy and rerun the check. Equality passes.

September 22 acceptance note: the delegated decision record supersedes the historical
pending-P0/P1/P2 wording in older demos and sections. Those outputs cannot record Leo's
personal validation, which remains unperformed. P3/P4 are still in progress.

### Deterministic JSON and HTML verification report

```bash
python -m examples.report_demo
```

Expected: the durable synthetic run reopens as COM-LINK-001 FAIL with one 2.0 dB sample
below the 3.0 dB threshold. The command builds and reopens canonical report JSON, renders
a self-contained HTML view in a temporary directory, reads it back unchanged and confirms
fault/check/detail callbacks each ran exactly once. Report generation accepts no callbacks.

Python API:

```python
report = VerificationReport.from_evidence(
    reopened_evidence,
    reopened_bindings,
    detail_task_id="report",
    provenance_task_id="fault",  # optional
)
json_text = report.to_json()
html_text = report.to_html()
reopened = VerificationReport.from_json(json_text)
```

The JSON records the run, UTC interval, COM-LINK-001 assessment, exact evidence/binding
identities, validated link-margin detail and optional synthetic source/plan/derived hashes.
Its SHA-256 is exposed as `report.sha256`. The deterministic HTML shows the same verdict,
threshold, minimum, failing samples and identities; it embeds escaped canonical JSON and
uses no JavaScript, network assets or mutable time. Evidence strings are HTML-escaped.

If ingestion/check/detail is blocked or missing, the report says `not_evaluated` or error
and marks detail unavailable. It cannot show PASS/FAIL without a valid link-margin detail
that agrees with the separate Boolean assessment. Input JSON is bounded to 4 MiB. Content
hashes prove byte identity, not authorship; HTML is a view, not a signature or replacement
for the durable databases. Raw telemetry and authenticated acquisition remain outside this
boundary; later sections document the implemented local export and dashboard integration.

Teaching note for Leo: the JSON is the controlled engineering record and HTML is its
readable projection. The renderer is not allowed to calculate a new verdict. If the stored
Boolean says FAIL but the detail says PASS, report generation stops instead of choosing
whichever answer is more convenient.

Optional exercise (not an approval request): run the demo twice and compare the printed
report SHA-256 within one preserved report input. Different runs have different run IDs and
timestamps, but reopening the same canonical JSON always produces identical HTML.

### Integrated communications operator command

Run the passing control from an installed development package:

```bash
chimera verify-link examples/fixtures/link_margin_passed.csv \
  --threshold-db 3.0 --output /tmp/chimera-link-pass
```

Expected exit 0 and `COM-LINK-001: pass`. The new output directory contains the saved
request, durable journal, immutable evidence store, portable evidence/bindings and canonical
JSON/HTML reports. For the deterministic failing control, add:

```bash
--fault-plan examples/fixtures/link_fault_plan.json
```

Expected exit 1 and `COM-LINK-001: fail`; this is a valid engineering finding, not a crashed
run. The source CSV is never modified. Malformed telemetry exits 2 before creating an output
directory. A pre-existing output directory exits 3 rather than being reused or overwritten.
Telemetry and fault-plan paths must resolve to regular files. Chimera classifies the opened
descriptor before its bounded read, so directories, devices and unwritten FIFOs exit 2 promptly
without creating output; a symbolic link to a regular file remains supported. This local control
is not a general I/O timeout or protection from a hostile filesystem.

To reopen a completed run, read `run_id` from `request.json` and supply the same source,
threshold, optional plan and output directory:

```bash
chimera verify-link examples/fixtures/link_margin_passed.csv \
  --threshold-db 3.0 --output /tmp/chimera-link-pass \
  --resume-run-id RUN_ID
```

A completed run reopens idempotently. If source bytes, threshold or plan changed, recovery
stops before pending callbacks. If an interrupted task is durably `running`, the existing P2
policy refuses automatic retry because its external outcome could be unknown. Conflicting or
symbolic-link output artifacts are also refused. Preserve the directory for investigation.

Teaching note for Leo: the saved request is like a test procedure cover sheet—it locks the
input, threshold and fault configuration to the run. Recovery is allowed only when that cover
sheet and the durable journal agree, preventing a restart from quietly becoming a different
test. This is a local command, not yet the November 7 browser dashboard or a hardware result.

### Deterministic completed-run handoff bundle

After a `verify-link` run completes, create and independently inspect one portable archive:

```bash
chimera export-link /tmp/chimera-link-pass --output /tmp/chimera-link-pass.zip
chimera inspect-link /tmp/chimera-link-pass.zip
```

Both commands print the run ID and COM-LINK-001 verdict. The ZIP contains canonical
`manifest.json`, `request.json`, `evidence.json`, `bindings.json`, `report.json` and
`report.html` in a fixed order with fixed metadata and no compression. The manifest records
the exact byte count and SHA-256 of each artifact. Exporting the same completed run to two
new paths produces byte-identical bundles.

Export first validates the complete saved run, then reconstructs the portable bytes from the
immutable validated view; it does not copy a workspace that could change after validation.
Inspection accepts only the six expected stored/unencrypted entries, checks every manifest
identity and reopens the artifacts through the same callback-free agreement boundary.
Existing or symbolic-link output is refused rather than overwritten.

Teaching note for Leo: the bundle is a sealed delivery envelope. The manifest lets another
engineer detect whether any enclosed page changed, while the inspector confirms all pages
still describe one coherent run. It proves content agreement—not who created the envelope,
when it was created, or whether the original radio measurement was authentic.

The multi-run dashboard exposes the identical bundle at
`/api/v1/runs/RUN_ID/handoff`. A browser downloads it as
`chimera-RUN_ID-handoff.zip`; the server builds it only from the validated startup snapshot
and does not write a server-side archive. Save the download, then use `chimera inspect-link`
against it before handoff.

### Read-only completed-run API

After `verify-link` finishes, inspect that one run through a local HTTP interface:

```bash
chimera serve-link /tmp/chimera-link-pass --port 8765
```

Open `http://127.0.0.1:8765/report`, or retrieve the versioned summary at
`http://127.0.0.1:8765/api/v1/run` and canonical report at
`http://127.0.0.1:8765/api/v1/report`. Press Ctrl+C to stop it.

The command validates the request, portable evidence, bindings, canonical report and HTML
before opening the socket. It recomputes the report without journal/database access or task
callbacks and refuses missing, oversized, symbolic-link, malformed or inconsistent
artifacts. It binds only to IPv4 loopback, supports GET only, enables no CORS permission and
has no update endpoint. Use it for a trusted local demonstration only; it has no login, TLS,
remote access, production-server hardening, live-run view or accessibility-tested dashboard.

Teaching note for Leo: the API does not invent a new verdict. Think of it as a display case
that first checks the report against its evidence and cover sheet; if those records disagree,
the case stays closed. The readable HTML is still a projection of canonical JSON.

Practical exercise: run the passing command above, compare `verdict` and `report_sha256` in
`/api/v1/run` with `/api/v1/report`, then change a copy of `report.html` and restart
`serve-link`. Expected result: startup refuses the inconsistent run rather than displaying it.

### Local completed-run dashboard

Put completed `verify-link` output directories directly inside one workspace, then start the
installed read-only dashboard:

```bash
mkdir -p /tmp/chimera-runs
chimera verify-link examples/fixtures/link_margin_passed.csv \
  --threshold-db 3.0 --output /tmp/chimera-runs/passing
chimera verify-link examples/fixtures/link_margin_passed.csv \
  --threshold-db 3.0 --fault-plan examples/fixtures/link_fault_plan.json \
  --output /tmp/chimera-runs/synthetic-failure || test $? -eq 1
chimera serve-dashboard /tmp/chimera-runs --port 8765
```

Open `http://127.0.0.1:8765/`. The list shows explicit PASS/FAIL and synthetic status.
Use the counted All validated, PASS, FAIL, Synthetic and Needs attention links to narrow the
HTML presentation; the links are bounded fixed views, not a search language. A selected view
does not alter the sealed workspace snapshot or the complete versioned JSON index. When you
open a run from PASS, FAIL or Synthetic, the breadcrumb returns to that same view; no account,
cookie or server-side session is involved. The table links to a run detail and its readable
or canonical JSON report, portable evidence,
requirement bindings and deterministic audit bundle. The versioned index is `/api/v1/runs`;
per-run audit resources are `/api/v1/runs/RUN_ID/report`, `/evidence`, `/bindings` and
`/handoff`. Use Tab/Shift+Tab and Enter to traverse native links; the interface does not
require a mouse or JavaScript. On the index, the first Tab reveals `Skip to run results`;
Enter moves focus beyond the repeated view controls to the result heading, and the next Tab
reaches a run when the selected view is nonempty. Run-detail pages provide the equivalent
`Skip to run evidence` control. The separately generated readable report does not repeat
these dashboard controls. A run link's accessible name includes its PASS/FAIL verdict and
`synthetic input: yes/no`, while the UUID stays visible in the table.

At startup Chimera inspects only the workspace's immediate entries, with a 1,000-entry
limit. Every candidate must pass the same request/evidence/binding/report/HTML agreement
checks as `serve-link`. Invalid entries remain listed for investigation but receive no run
route. Duplicate run IDs make every conflicting entry invalid rather than letting directory
order choose the displayed record. Restart the command to discover newly added runs.

Teaching note for Leo: the dashboard is an index of sealed evidence packages, not a repair
tool. Showing a broken package as “invalid” is safer than silently hiding it, while refusing
its detail route prevents a polished page from lending it false credibility. The skip link
starts hidden off-screen and appears when focused: this avoids repeating five view links on
every keyboard pass without removing those useful controls for anyone who needs them.

Current boundary: local IPv4 loopback, read-only GET requests, no CORS, accounts, TLS,
remote hosting, live progress or control. Semantic HTML and keyboard fundamentals are
implemented. Automated headless-Chromium coverage exercises bypass focus, contextual run-link
names and a native Tab/Enter journey at desktop and mobile width; manual-device,
screen-reader/WCAG and your operator walkthrough remain pending before P5 acceptance.

### P3/P4 integrated candidate control

Run the exact engineering control used by the P3/P4 candidate packet:

```bash
python -m examples.p34_candidate_demo
```

It creates a temporary workspace and reports eight explicit controls: valid telemetry
produces durable PASS evidence; a natural below-threshold sample and a deterministic
synthetic fault both produce traceable FAIL evidence; repeated fault injection agrees;
multiple malformed telemetry shapes create no output state; missing evidence stays explicitly
unavailable; completed-run resume preserves the portable artifacts; the handoff independently
reopens; and the dashboard download is byte-identical to the file export. The temporary
workspace is removed afterward.

Teaching note for Leo: this is a chain-of-custody rehearsal. A PASS/FAIL result is useful
only if Chimera can show which input, requirement, durable record and report belong together,
then hand the same sealed package to another operator. The control proves that software
agreement with synthetic fixtures; it does not authenticate a human, trusted clock or radio
measurement and it is not phase acceptance.

See the [September 29 P3/P4 candidate packet](reviews/2026-09-29-p34.md) for the guided
exercise, expected output, coverage matrix and remaining gate work.

### P3/P4/P5 operator acceptance preparation

Use this only from the exact clean candidate checkout. Replace `CANDIDATE_COMMIT` with the
full 40-character commit explicitly published in the latest dated acceptance record or active
draft-PR update; never infer it from a branch name or reuse an older packet's pinned SHA. The
[November 2 exact-candidate review](reviews/2026-11-02.md) records its then-current candidate
and remains a runbook, but its pinned commit predates later hardening and is not the current
candidate. The
[October 24 detailed packet](reviews/2026-10-24-p345-operator-acceptance.md) remains the
phase-checklist crosswalk. The command refuses a different or dirty `HEAD`, an output inside
the repository, and any existing or symbolic-link output.

```bash
git switch --detach CANDIDATE_COMMIT
python -m examples.operator_acceptance_prep \
  --candidate-commit CANDIDATE_COMMIT \
  --output /tmp/chimera-p345-acceptance
```

Expected: eight `PASS P345-*` lines and paths to `acceptance-preparation.json` and
`operator-observations.md`. The persistent output includes three dashboard runs (PASS,
natural FAIL and explicitly synthetic FAIL), three refused malformed inputs, an explicit
missing-evidence report, two byte-identical file handoffs and the matching dashboard
download. The canonical preparation record identifies every retained review input, run
artifact, handoff and worksheet with relative paths, byte counts and SHA-256.

The tool builds in a private sibling staging directory and publishes only after every
engineering control succeeds. It never replaces an existing destination. Two executions
have different run IDs and timestamps; canonical JSON makes each record unambiguous, not
identical to every other execution. The Git SHA and content hashes identify bytes but do not
sign the run, attest who executed it or authenticate a measurement.
If an exceptional filesystem failure leaves `.PUBLISHING` in the final directory, do not
use any content there as evidence; choose a new output after investigating the failed write.

Open `operator-observations.md` before starting the dashboard:

```bash
python -m chimera.cli serve-dashboard \
  /tmp/chimera-p345-acceptance/runs --port 8765
```

The worksheet guides the same-computer keyboard journey, report/handoff inspection and
actual observation record. It is deliberately generated with every human field unchecked
and every phase disposition pending. Before the 25–30 minute review, prepare the same-computer
Linux/local-filesystem checkout with Git, Python 3.11 or 3.12 and a desktop browser, then run
from the clone root with output outside the repository. The review must compare the P3 source
CSV/fault plan and synthetic limitation, trace P4 source identity through request,
COM-LINK-001, JSON/HTML reports and handoff, and record D-004–006 plus P3/P4/P5 separately.
The loopback-only server cannot be tested from a separate phone without changing the approved
network boundary. Record a physical-device observation only when the browser runs on that
same device under an explicitly supported setup. Record screen-reader evidence only from an
actually used compatible arrangement such as Orca/Linux; other operating systems require a
separately prepared supported setup, otherwise leave the field unperformed. Automated
Chromium and a 390-pixel viewport do not fill those fields. A critical acceptance blocker
requires correction or an explicit scope/baseline change, not a conditions label.

Teaching note for Leo: this workspace is a prepared lab bench. Automation lays out and
checks the instruments, samples and sealed evidence, while the blank worksheet preserves
the questions only you or another actual operator can answer: Was the journey understandable,
what was confusing, and is the result acceptable for the phase?

### M5 sponsor decision-record validation

Use the [M5 acceptance session](reviews/2026-12-09-m5-acceptance-session.md) only after an exact
candidate is selected and M4 is approved or approved with conditions. Create a new private record
outside the repository; existing and symbolic-link outputs are refused:

```bash
python -m examples.m5_decision_record prepare /tmp/chimera-m5-decision.json
python -m examples.m5_decision_record inspect /tmp/chimera-m5-decision.json
```

The initial record is intentionally all pending/not performed. Version 1 has exact fields for
candidate choice, reviewer context, three human observations, nine final scenarios, D-004–006,
P3/P4/P5, residual risk, M4/M5 and owned conditional actions. Performed scenarios require a
unique normalized relative POSIX evidence reference and SHA-256. After scenario execution,
verify the referenced bytes beneath one private outside-checkout root:

```bash
python -m examples.m5_decision_record verify-evidence \
  /tmp/chimera-m5-decision.json --evidence-root /absolute/path/to/private/m5-evidence
```

The verifier follows no symbolic links, accepts only bounded regular files and checks both passed
and failed performed scenarios. The inspector fails closed on unknown fields, permissive type
coercion, naïve timestamps, candidate substitution, missing review context, inconsistent gates,
unperformed acceptance scenarios and conditional decisions without an owner/date.

The printed semantic SHA-256 identifies canonical JSON meaning, not the original whitespace. It
does not authenticate Leo, establish trusted time, sign evidence, accept risk or authorize a tag,
release or deployment. Preserve the actual response and supporting evidence separately; do not
commit sensitive personal data merely to use the validator.

### P7 local-prototype performance baseline

From an exact clean candidate checkout, write the machine-readable result outside the
repository:

```bash
CANDIDATE_COMMIT=$(git rev-parse HEAD)
python -m examples.release_performance \
  --candidate-commit "$CANDIDATE_COMMIT" \
  --output /tmp/chimera-release-performance.json
```

The fixed synthetic workload creates 10,000 strict CSV samples, then measures ten fresh
integrated runs through the public Python operator boundary behind `verify-link`, ten handoff
create/inspect round trips and five dashboard workspace-snapshot openings over the ten
completed runs. Interpreter/CLI-process startup, HTTP handling and browser rendering are not
timed. It expects the last 2.0 dB sample to produce COM-LINK-001 FAIL against
the 3.0 dB threshold. The canonical JSON record contains every elapsed-time sample,
p50/p95/max, explicit targets, target results, candidate SHA and a non-identifying runtime
description. The command checks the same clean commit before measurement and publication and
never replaces an output or writes the record inside the checkout.

Expected on the supported development environment: three `PASS` lines. The prototype
regression budgets are operator p95 at most 3,000 ms, handoff p95 at most 1,000 ms and
dashboard-snapshot p95 at most 3,000 ms. Nearest-rank p95 is the observed maximum for these
ten/five-sample sets. A missed budget exits 1 and remains evidence to
investigate; an invalid candidate or unavailable output exits 2. Timings vary by machine, so
keep the environment and raw samples with any comparison.

Teaching note for Leo: this benchmark times the whole path an operator depends on, not one
fast internal function. The generous limits act like a smoke alarm for large regressions.
They do not promise production capacity, concurrency, remote-service latency or radio
performance; those require different authorized workloads and environments.

### P7 local-prototype threat-model assessment

Read the human threat inventory in [`THREAT_MODEL.md`](THREAT_MODEL.md). From the exact clean
candidate checkout, write its machine assessment outside the repository:

```bash
CANDIDATE_COMMIT=$(git rev-parse HEAD)
python -m examples.release_threat_model \
  --candidate-commit "$CANDIDATE_COMMIT" \
  --output /tmp/chimera-release-threat-model.json
```

The fixed version-1 model covers the typed-input, trusted-callback, mutable-filesystem,
completed-artifact, loopback-browser and CI boundaries. The command validates canonical JSON,
duplicate/unknown fields, identifiers and cross-references; confirms every control cites
declared requirements and regular files tracked in the exact candidate; records every cited
file's byte count/SHA-256; and checks that `must_fix_before_m4` matches the threat
dispositions. It rechecks the clean commit immediately before atomic no-replace publication.

Expected for the current bounded model: five `PASS THREAT-*` lines and
`status: model_complete`. Invalid input or unsafe output exits 2. A model with an open
`must_fix_before_m4` threat preserves a canonical assessment but exits 1. Do not describe
`model_complete` as “secure”: it means only that model structure, candidate binding and
evidence references passed. It is not a penetration test, mitigation-effectiveness proof,
security certification, residual-risk acceptance or P7 closure.

The present disposition assumes one authorized operator on a trusted local host and no
secrets or personal data. Same-host loopback access, unsigned evidence, trusted unsandboxed
callbacks without timeout/cancellation, local-path trust and mutable CI inputs remain
explicit residual risks for M4 review. Remote access, sensitive data, untrusted callbacks or
authenticity guarantees require a new versioned boundary and controls.

Teaching note for Leo: Chimera's hashes are tamper-evident seals, not signatures. They prove
that the pieces agree with the named bytes, but they do not prove who produced those bytes.
That distinction keeps the release claim defensible while M4/M5 acceptance remains pending.

### P7 release-readiness assessment

The fixed [`release-readiness-v1.json`](release-readiness-v1.json) manifest prepares three
inputs for M4 review: complete requirement coverage, a dated open-defect snapshot and the
required operator/release guide headings. From the exact clean candidate checkout, write its
machine assessment outside the repository:

```bash
CANDIDATE_COMMIT=$(git rev-parse HEAD)
python -m examples.release_readiness \
  --candidate-commit "$CANDIDATE_COMMIT" \
  --output /tmp/chimera-release-readiness.json
```

Expected for the current inventory: five `PASS READINESS-*` lines and
`status: review_inputs_complete`. The record includes the manifest digest, every referenced
file's byte count/SHA-256, the declared/covered requirement counts, guide and heading counts,
six open defects with their fixed/verified engineering dispositions, zero current release
blockers, the exact age in seconds of the dated defect snapshot at assessment generation,
and the still-pending human evidence. An unresolved defect is retained in the
record, changes READINESS-002 to `blocked`, and exits 1. Invalid input or unsafe output exits
2. The command never replaces an output and checks the clean commit before assessment and
again before publication.

The current program-head manifest records the December 18 connected listing: #4, #14, #25, #28,
#51 and #52. All six are open, fixed/verified pending draft-PR integration and not declared
release blockers. This refresh supersedes only the current offline inventory. Exact candidate `b6b6878`
embeds the preceding 136/136 inventory and November 18 four-defect snapshot in its separately
retained v4 nomination and archive. The later program head adds NOMINATE-008/009 and
REHEARSAL-006, validates 139/139 and carries the December 18 manifest snapshot; it is not a new
candidate. Historical v3
remains immutable with its earlier three-defect November 9 snapshot.
Assessment schema v2 makes snapshot age machine-visible and the M4 packet rechecks the
arithmetic, but that number is not a
freshness threshold or trusted timestamp. Refresh again before the actual M4 disposition.
Likewise, a tracked test file or present manual heading is an index to
evidence—not proof that the test passed or the guide worked for an operator. Use the hosted
CI logs and actual walkthrough observations alongside this record.

Teaching note for Leo: this assessment is a packing list, not a flight clearance. It proves
that the review has not silently omitted a requirement, known defect or required guide
section; Leo still decides whether the assembled evidence is sufficient to enter final
acceptance testing.

### P7 M4 release-candidate evidence packet

The packet composes the four exact-candidate controls above into one bounded ZIP for M4
review: the complete operator-acceptance workspace, performance record, threat-model record,
release-readiness record, exact candidate guides/manifests, and a blank M4 acceptance
script.

For the normal rehearsal, use the one-command wrapper from an exact clean checkout. It
uses fail-closed publication into one new outside-checkout directory and leaves the human
fields pending:

```bash
CANDIDATE_COMMIT=$(git rev-parse HEAD)
python -m examples.release_review_rehearsal \
  --candidate-commit "$CANDIDATE_COMMIT" \
  --output /tmp/chimera-m4-review
```

Expected: component statuses, `packet: packet_complete_for_m4_review`, receipt and packet
SHA-256 values, and paths to `review-rehearsal.json` plus
`chimera-m4-evidence.zip`. The canonical receipt identifies every regular output except
itself with a sorted relative path, byte count and SHA-256. A coherent release-control blocker
is retained as a bounded namespaced string (for example
`performance:operator_run_p95_ms`) under `blocked_by_release_controls` and returns 1. Invalid
candidate, output or publication state returns 2 and no complete final directory. A
`.PUBLISHING` marker means
the directory is incomplete and must not be used. The command never uploads, merges, tags,
releases or deploys. CI also builds and inspects the portable archive described below, but it
does not upload or retain either the rehearsal directory or archive.

Reinspect an already published directory without consulting the candidate checkout or
changing the directory:

```bash
python -m examples.release_review_rehearsal \
  inspect /tmp/chimera-m4-review
```

Expected: the same component, packet, candidate, receipt and packet-identity summary. Exit 0
means the directory is coherent and complete for review; exit 1 preserves a coherent release
blocker; exit 2 rejects an incomplete, malformed, added, removed, changed, reindexed or
packet-divergent directory. The inspector derives the candidate from the receipt. It does not
prove who produced the directory, authenticate its source or grant a phase decision.

### P7 portable review-rehearsal archive

After a rehearsal directory passes the inspector, export its exact regular files into one
deterministic stored ZIP outside both the checkout and rehearsal directory:

```bash
python -m examples.release_review_archive \
  build --rehearsal /tmp/chimera-m4-review \
  --output /tmp/chimera-m4-review.zip
python -m examples.release_review_archive \
  inspect /tmp/chimera-m4-review.zip
```

Repeated export of the same directory produces identical bytes. The archive contains exactly
the canonical receipt and every receipt-indexed artifact in sorted POSIX-path order, with
fixed ZIP metadata and no compression. Inspection rejects missing, added, duplicate,
compressed, encrypted, renamed, traversing, prefixed or changed members; it extracts nothing
with `ZipFile.extract` and stages only validated regular files in a private temporary
directory before reusing the full rehearsal inspector. Exit 0 means a coherent complete
rehearsal, exit 1 preserves a coherent release-control blocker, and exit 2 means the archive
is invalid. All authority remains pending.

Move the finished archive to an authorized managed persistent location if it must survive the
local workspace. GitHub Actions deliberately provides no upload, retention, authentication or
provenance service. For the current synthetic candidate, the program has explicitly retained
one vetted archive at
[`docs/evidence/chimera-m4-review-be1012e.zip`](evidence/chimera-m4-review-be1012e.zip).
Its exact size and SHA-256 are pinned by regression, and the portable inspector cross-checks
its candidate, receipt, packet and still-pending authority against the separately retained v5
nomination. The v3/v4 archives remain immutable historical evidence. These bounded repository
artifacts are not a general evidence store and cannot recover
the already-lost v2 rehearsal directory. A changed candidate still needs fresh rehearsal,
hosted evidence, retained archive and a separate superseding nomination.

Reinspect the retained copy without Git or the source rehearsal directory:

```bash
python -m examples.release_review_archive inspect \
  docs/evidence/chimera-m4-review-be1012e.zip
```

Expected: candidate `be1012e313aaa7a5429e910741410ff715163c49`, archive SHA-256
`ae6d3f25…1aab5`, `packet_complete_for_m4_review`, and pending P3/P4/P5, M4/M5 and
human authority.

To materialize the already validated embedded M4 packet for the actual review, use a new
outside-checkout directory:

```bash
python -B -m examples.release_review_archive inspect \
  docs/evidence/chimera-m4-review-be1012e.zip \
  --extract-packet-to /tmp/chimera-m4-v5-packet
```

The command validates the complete retained archive and rehearsal before creating persistent
output, stages only the embedded packet privately, revalidates that packet and then reuses the
packet's safe extractor. It refuses an existing path, symbolic link, unavailable parent or any
output inside the checkout. It does not generally unpack the outer archive or call
`ZipFile.extract`. Expect `M4-ACCEPTANCE-SCRIPT.md`, the assessments and the
`operator-acceptance` workspace under the new directory; the script remains **NOT PERFORMED**.
A coherent release-control blocker can still be extracted for investigation, but the command
returns 1 and does not translate that evidence into readiness or acceptance.

Before review, validate every retained archive pair and select the current engineering
nominee with one read-only command:

```bash
python -B -m examples.release_candidate_nomination inspect-retained
```

Expected: v3 and v4 are reported as superseded, v5 candidate `be1012e…163c49` is reported as the
current engineering nominee, both resolved v5 paths are shown, and P3/P4/P5, M4/M5 and human
acceptance remain pending. The command validates all three pairs completely before printing any
lineage summary, requires both the v3 origin and explicit v5/current-candidate tail, rejects
nonconsecutive version numbers, duplicate candidates or non-increasing nomination timestamps,
and writes no retained input or persistent output. `-B` suppresses incidental Python
bytecode caches. Exit 2 suppresses the current-nominee success statement.

To troubleshoot one pair or validate a supplied pair outside the repository catalog, use the
single-pair read-only inspector:

```bash
python -m examples.release_candidate_nomination inspect-archive \
  docs/m4-candidate-nomination-v5.json \
  --archive docs/evidence/chimera-m4-review-be1012e.zip
```

This first performs the archive's bounded deterministic-ZIP and full rehearsal checks. It
then validates the canonical nomination and embedded hosted-CI snapshot, and requires exact
agreement on the candidate, receipt, packet, component/rehearsal fields, dated defect snapshot
and computed snapshot age. It also rechecks chronology and every pending-authority field. Exit
0 is engineering-evidence agreement only; exit 2 reports a malformed input or any divergence
without a success summary. The command writes neither input and does not need the removed
source rehearsal directory.

Expected: `nominated_for_m4_review`, candidate `be1012e…163c49`, nomination SHA-256
`9eb093f2…9f62f`, the matching receipt/packet SHA-256 values, the resolved input paths and the
explicit pending-authority statement. The single-pair command validates archive status and bytes
internally but does not repeat the archive-only summary. Its embedded candidate readiness
record remains 136/136 requirements. The later program head adds NOMINATE-008/009 and
REHEARSAL-006 and validates 139/139; that does not change the immutable archive or nominate the
program head.

The expanded component procedure below remains useful for troubleshooting or separately
retaining a blocked source record. Prepare every input from the same clean commit into new
outside-checkout paths:

```bash
CANDIDATE_COMMIT=$(git rev-parse HEAD)
REVIEW_ROOT=$(mktemp -d)

python -m examples.operator_acceptance_prep \
  --candidate-commit "$CANDIDATE_COMMIT" \
  --output "$REVIEW_ROOT/operator-acceptance"
python -m examples.release_performance \
  --candidate-commit "$CANDIDATE_COMMIT" \
  --output "$REVIEW_ROOT/performance.json"
python -m examples.release_threat_model \
  --candidate-commit "$CANDIDATE_COMMIT" \
  --output "$REVIEW_ROOT/threat.json"
python -m examples.release_readiness \
  --candidate-commit "$CANDIDATE_COMMIT" \
  --output "$REVIEW_ROOT/readiness.json"
```

Each command refuses an existing output. A performance, threat or readiness blocker writes
its record and returns 1; retain that record rather than rerunning until a convenient pass.
Build the packet from the records actually produced:

```bash
python -m examples.release_candidate_packet build \
  --candidate-commit "$CANDIDATE_COMMIT" \
  --acceptance-workspace "$REVIEW_ROOT/operator-acceptance" \
  --performance-record "$REVIEW_ROOT/performance.json" \
  --threat-record "$REVIEW_ROOT/threat.json" \
  --readiness-record "$REVIEW_ROOT/readiness.json" \
  --output "$REVIEW_ROOT/chimera-m4-evidence.zip"

python -m examples.release_candidate_packet inspect \
  "$REVIEW_ROOT/chimera-m4-evidence.zip" \
  --extract-to "$REVIEW_ROOT/extracted"
```

The builder and portable inspector independently cross-check the source contracts. They
derive performance results from the fixed thresholds and measured p95 values, reconcile the
threat/readiness summaries with the bundled candidate documents, recheck the operator
controls, enforce source chronology and accept only the exact version-1 member allowlist.
Extraction creates a new directory, never overlays existing data, and rejects unsafe ZIP
paths or file/path-prefix collisions.

`packet_complete_for_m4_review` means the packet is internally complete for review.
`blocked_by_release_controls` means the packet was retained but at least one performance,
threat or readiness control blocks M4. Neither status proves CI passed, authenticates who
produced the bytes, grants P3/P4/P5 disposition, enters final acceptance testing, accepts
the product, merges the PR, tags a release or deploys anything. The generated
`M4-ACCEPTANCE-SCRIPT.md` remains unchecked until Leo actually performs and records the
review.

Teaching note for Leo: think of the ZIP as a sealed review binder, not an approval stamp.
It makes silent substitutions and omissions visible; the decision still comes from the
actual engineering results and your recorded acceptance response.

### P7 M4 engineering candidate nomination

After the exact candidate's push and PR-integration workflows have completed and been
inspected through the connected repository integration, preserve those observations in one
canonical JSON file outside the checkout. The document names the development branch, source
candidate, inspection time and exactly two runs in this order: `push`, then `pull_request`.
Each run records its numeric ID/URL, workflow name `test`, tested commit SHA, source candidate
SHA, successful conclusion and these successful jobs in order: `Chromium dashboard journey`,
`Python 3.11`, `Python 3.12`. The push tested SHA must equal the candidate; the PR tested SHA
may be GitHub's generated merge commit but its source candidate must still match.

From a trusted checkout containing the nomination tool, bind that connected snapshot to an
already published exact-candidate rehearsal. Both output paths stay outside the repository,
and the nomination must be a sibling or otherwise separate file—not a new member inside the
sealed rehearsal directory:

```bash
python -m examples.release_candidate_nomination build \
  --rehearsal /tmp/chimera-m4-review \
  --ci-evidence /tmp/chimera-m4-ci-evidence.json \
  --output /tmp/chimera-m4-candidate-nomination.json

python -m examples.release_candidate_nomination inspect \
  /tmp/chimera-m4-candidate-nomination.json \
  --rehearsal /tmp/chimera-m4-review
```

Expected: `engineering-state: nominated_for_m4_review`, the same full candidate SHA, and
nomination, receipt and packet SHA-256 values. Both commands finish by retaining P3/P4/P5,
M4/M5 and human acceptance as pending. The builder refuses a blocked rehearsal, a wrong or
failed hosted run, missing matrix job, candidate mismatch, stale identity, existing output,
symbolic link, output inside the checkout/rehearsal or noncanonical input. Inspection writes
nothing and detects later changes to either record or rehearsal.

The record exposes how old the dated defect snapshot was when nomination occurred, but sets
no freshness threshold and does not establish trusted time. Refresh connected defect state
again immediately before M4 disposition. The CI JSON is a caller-supplied inspection
snapshot: Chimera validates and hashes it offline, but does not query GitHub or prove who
created it. Keep the actual workflow URLs and inspected logs with the program record.

Teaching note for Leo: nomination is placing an exact sealed binder on the review desk, not
signing its approval page. The SHA prevents the implementation from moving silently; your
M4 decision still determines whether it may enter final acceptance testing.

### Two-root M5 session preflight

The [M5 session](reviews/2026-12-09-m5-acceptance-session.md) deliberately separates the current
program-control checkout from the exact candidate. Never switch the control checkout to retained
v4: that older candidate does not contain the newer decision validator. Keep the private decision
record and evidence root outside both Git roots, select the exact candidate with complete review
context, and run:

```bash
(cd "$CONTROL_ROOT" && python -m examples.m5_decision_record preflight \
  "$DECISION_RECORD" --control-root "$CONTROL_ROOT" \
  --candidate-root "$CANDIDATE_ROOT")
```

Before scenario activity, no evidence root is needed. Once any scenario is performed, add
`--evidence-root "$EVIDENCE_ROOT"`; preflight then refuses missing, escaped, symbolic, changed,
oversized or digest-mismatched evidence and an evidence root inside either checkout.

`observation_ready` permits the pre-M4 human exercise, not M5 acceptance. After actual
observations and prerequisite dispositions, coherent M4 approval advances to
`m5_scenario_ready`; all passing final scenarios advance to `m5_disposition_ready`. A final
response produces `disposition_recorded`, which may still mean request changes or defer. Every
conditional disposition must be named in an owned action's `decision_ids`. Preflight writes
nothing and creates no observation, decision, tag, release or deployment. Evidence verification
proves local byte/digest agreement at inspection, not producer identity, trusted time, scenario
semantics, measurement authenticity or sponsor authority.

The current corrected program record is
[`docs/m4-candidate-nomination-v5.json`](m4-candidate-nomination-v5.json). It names exact
candidate `be1012e313aaa7a5429e910741410ff715163c49`, binds successful connected push run
`50478890157` and PR-integration run `50478894273` (tested merge `0904b7d…759a`), and matches
the separately retained archive's receipt `aab4dd7…2592` and packet `9f58aba…7d49`. The archive
is 805,036 bytes with SHA-256 `ae6d3f25…1aab5`. Its dated snapshot has six fixed/verified
defects and zero declared release blockers. Every phase and human authority remains pending.

The now-superseded v4 program record remains byte-for-byte unchanged at
[`docs/m4-candidate-nomination-v4.json`](m4-candidate-nomination-v4.json), with its matching
archive and four-defect historical snapshot.

The now-superseded v3 program record is
[`docs/m4-candidate-nomination-v3.json`](m4-candidate-nomination-v3.json). It names exact
candidate `9edce78f8fc2b2033eefe78421c475a8cbc62ce0` and remains matched to its separately
retained 767,529-byte archive with SHA-256 `638bbb07…c2cc`. v4 supersedes this engineering
evidence without rewriting it.

The corrected but now superseded v2 program record is
[`docs/m4-candidate-nomination-v2.json`](m4-candidate-nomination-v2.json). It names exact
candidate `594b03c2a7fcd62548d9eea8b3f7a73f8584555d` and superseded v1 without changing it.
Its connected push and PR-integration runs, generated merge commit, receipt and packet
identities remain truthful historical evidence; its separately sealed rehearsal directory
was not retained.

The historical retained program record is
[`docs/m4-candidate-nomination-v1.json`](m4-candidate-nomination-v1.json). It names exact
candidate `04606a4b87c270fdce37fd3673ec18c74af82a54`, its connected push and PR-integration
runs, the generated merge commit actually tested by the PR run, and the receipt/packet
identities. It is a durable copy of the outside-checkout output; reinspection still requires
the corresponding sealed rehearsal directory. The file is engineering evidence, not Leo's
walkthrough, M4/M5 decision or product acceptance. Branch regression pins the retained file's
exact SHA-256 plus its receipt, packet and hosted-CI identities and refuses any in-place change
or authority grant. A legitimate replacement must therefore be a separately named superseding
record. For v1/v2, regression does not claim that either rehearsal was reinspected; for v3
and v4 it portably reinspects each separately retained deterministic archive. Issue
[#28](https://github.com/lvlunario/project-chimera/issues/28) found a candidate-bound blocked-
receipt schema defect after that nomination. The v1 record remains truthful historical evidence,
but it is not the corrected candidate; v2, v3 and then v4 record fresh local and hosted
successor evidence without rewriting history.

## Phase approval instructions

Use the [phase approval guide](APPROVALS.md) for P0–P7 verification and validation checklists,
required evidence, walkthroughs, expected results and decision records.
Each phase packet must include these checks and candidate-specific runnable instructions.
Engineering verification and Leo's acceptance are tracked separately; no phase is
accepted from silence or from a test count alone.
