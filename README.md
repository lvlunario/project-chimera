# Chimera — Engineering Verification Platform

**Magnum Opus** is the development program for Chimera: an open-source platform
that runs engineering checks, evaluates requirements, and preserves the evidence
needed to investigate failures and hand results to another engineer.

**Prototype target: December 12, 2026. Program manager: Leo (project owner).**

## Start here

Implementation and detailed documentation currently live on
[`magnum-opus/development`](https://github.com/lvlunario/project-chimera/tree/magnum-opus/development)
in [draft PR #1](https://github.com/lvlunario/project-chimera/pull/1). The repository homepage is the project
entry point; the implementation has not been merged into `main`.

| What you need | Where to go |
|---|---|
| Understand the engineering and leadership case in 60–90 seconds | [Recruiter case study](docs/PORTFOLIO.md) |
| See the product and its engineering story in five minutes | [Five-minute portfolio demo](docs/DEMO.md) |
| Contribute or report a security concern | [Contributing guide](CONTRIBUTING.md) · [Security policy](SECURITY.md) |
| Make the current candidate-path decision | [M5 executive decision brief](docs/reviews/2026-12-08-m5-executive-decision-brief.md) |
| Run the staged two-root M5 observation and acceptance session | [M5 acceptance session](docs/reviews/2026-12-09-m5-acceptance-session.md) |
| Current implementation and installation instructions | [Development README](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/README.md) |
| Product concepts and operating instructions | [Project manual](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/MANUAL.md) |
| Deadlines and deliverables | [Roadmap](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/ROADMAP.md) |
| Your verification, validation and approval instructions | [Phase approval guide: P0–P7](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/APPROVALS.md) |
| First concept review and scope decisions | [P0 review](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/reviews/2026-09-14.md) |
| Core-engine evidence and practical approval exercise | [P1 approval packet](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/reviews/2026-09-15-p1.md) |
| Durable execution verification and validation exercise | [P2 approval packet](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/reviews/2026-09-22-p2.md) |
| Current P3/P4/P5 operator exercise | [October 24 acceptance packet](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/reviews/2026-10-24-p345-operator-acceptance.md) |
| Latest weekly concept review | [November 2 exact-candidate gate review](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/reviews/2026-11-02.md) |
| Ongoing changes, test evidence and next steps | [Daily engineering logs](https://github.com/lvlunario/project-chimera/tree/magnum-opus/development/docs/daily) |
| Requirements and quality approach | [Requirements](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/REQUIREMENTS.md) · [Quality plan](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/QUALITY.md) |

## Progress snapshot — December 18, 2026

The development branch includes:

- A local dependency-aware workflow engine and strict JSON workflow CLI with descriptor-first
  regular-file enforcement before bounded input reads.
- Versioned JSON evidence that can be reopened without executing checks again.
- Separate requirement verdicts and execution outcomes, plus versioned requirement bindings.
- Atomic SQLite storage for completed runs and their selected bindings.
- A Linux-owned per-task journal with pending-only restart and exact task-commit reconciliation.
- Callback-free completed-journal export into the existing evidence/storage/verdict workflow.
- Strict timestamp/link-margin CSV ingestion with exact input SHA-256 identity,
  deterministic synthetic fault plans, failing-sample evidence and passing/malformed controls.
- Descriptor-first regular-file enforcement that rejects FIFO, device and directory telemetry
  or fault-plan input promptly while preserving symlink-to-regular-file compatibility.
- A canonical reopened-evidence JSON report and deterministic self-contained HTML view.
- An integrated `chimera verify-link` operator command from strict CSV and optional
  fault plan through journal, immutable reopen, verdict and JSON/HTML report.
- A deterministic self-verifying ZIP handoff plus independent inspection command.
- Read-only loopback API and multi-run dashboard that cross-validate completed artifacts,
  keep invalid packages visible, provide bounded investigation views, and download the
  same validated handoff bundle.
- Test-only headless-Chromium coverage for native keyboard navigation, desktop/mobile-width
  rendering, first-focus bypass links, contextual run names, security headers, and
  download/reopen behavior.
- An exact-clean-commit operator-acceptance preparation workspace with machine evidence and
  a deliberately unfilled worksheet bound to its prepared Linux/local review environment,
  complete P3/P4 trace prompts and separate D-004–006/P3–P5 dispositions.
- A versioned exact-commit P7 performance control for the synthetic operator, handoff and
  dashboard workload, with explicit local-prototype regression budgets.
- A versioned local-prototype threat model and exact-clean-candidate assessment that trace
  ten threats to current controls, evidence files and explicit residual risks without
  claiming security or human acceptance.
- An exact-clean-candidate release-readiness inventory covering every declared requirement,
  the dated open-defect snapshot, required guide headings and pending human decisions without
  translating inventory completeness into release approval. Assessment schema v2 exposes the
  snapshot age at assessment and packet validation rejects coherent schema downgrade.
- A bounded exact-candidate M4 evidence packet that composes and portably reinspects the
  operator, performance, threat and readiness records while retaining a blank acceptance
  script and pending M4/M5 decisions.
- A one-command exact-candidate review rehearsal that prepares those existing records and
  packet with fail-closed publication and a canonical receipt, plus bounded read-only
  reinspection of a published directory, without granting acceptance.
- A deterministic local archive for one validated rehearsal, with byte-identical repeat
  export, portable bounded inspection and validate-first materialization of only its embedded
  M4 packet into a new outside-checkout directory. CI validates but does not upload runner
  artifacts; the program explicitly retains the current nominee's vetted synthetic archive at
  [docs/evidence/chimera-m4-review-b6b6878.zip](docs/evidence/chimera-m4-review-b6b6878.zip).
- Versioned exact-SHA M4 engineering nominations: historical
  [v1](docs/m4-candidate-nomination-v1.json), [v2](docs/m4-candidate-nomination-v2.json) and
  [v3](docs/m4-candidate-nomination-v3.json) remain immutable, while exact tested candidate
  `b6b6878a3c4fdc700683508a19b5a5bc2e178671` is retained in superseding
  [v4](docs/m4-candidate-nomination-v4.json). All keep every phase and human decision pending;
  branch regression pins every record and portably reinspects both retained archives.
- A bounded fix for [issue #28](https://github.com/lvlunario/project-chimera/issues/28) that
  preserves namespaced string blockers in a coherent failed rehearsal; the corrected exact
  candidate passed fresh local and hosted evidence before its separate superseding nomination.
- A fail-closed M5 scenario-evidence verifier that binds every performed scenario's portable
  relative reference to bounded regular-file bytes under an outside-checkout evidence root;
  preflight requires this verification before a performed scenario can advance toward disposition.
- An installable Python package and CI on Python 3.11 and 3.12, with reviewed full-SHA
  checkout/setup pins whose exact upstream releases declare the Node 24 action runtime. Both
  hosted Python jobs enforce the complete normal and optimized regression suites and safely
  materialize the exact retained v4 packet into runner-temporary storage after lineage inspection.
- A stabilization-only hosted wheel-build toolchain pinned to `packaging==26.4`,
  `setuptools==84.2.1` and `wheel==0.48.0`, without narrowing the package's public
  `setuptools>=77` build compatibility floor.
- Pinned Python CodeQL `security-extended` analysis on development/main pushes and pull
  requests, with minimum explicit permissions and regression-locked workflow boundaries.
- A verified five-minute portfolio journey that demonstrates PASS/FAIL evidence, independent
  handoff inspection, the local dashboard and explicit validation/acceptance boundaries.
- A tested recruiter case study that connects architecture, failure investigation, quality
  evidence and program leadership without converting engineering readiness into acceptance.
- Tested contribution and vulnerability-intake policies that define safe participation,
  verification, evidence preservation and disclosure without implying released-product support.
- A versioned installed-runtime surface contract that locks the exact wheel members, metadata,
  console commands, dependency boundary and public API, including RECORD integrity checks.
- Concurrent runtime-surface builds isolated in private source/output roots, with dual-wheel
  contract verification and a checkout non-mutation regression.
- A versioned paired-build contract and CI gate that proves same-source, same-host-interpreter,
  pinned-toolchain wheel byte repeatability across distinct roots, mtimes and hash seeds.
- An explicit Ubuntu 24.04 generation for every hosted test and CodeQL job, with a contract test
  that prevents the moving `ubuntu-latest` alias from silently returning.
- A tested M5 executive decision brief that distinguishes retained v4 from later program-head
  hardening and preserves every sponsor decision as pending until actually recorded.
- A fail-closed M5 sponsor-record validator and candidate-gated acceptance session that reject
  contradictory authority, incomplete scenarios and silent candidate substitution.
- A two-root M5 launch preflight that preserves the program validator while binding a distinct
  clean checkout to the exact candidate, reports the allowed session stage, and requires explicit
  owned-action coverage for every conditional disposition.

The [October 24 implementation evidence](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-10-24.md),
[October 25 packet-publication record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-10-25.md),
the [October 26 weekly-review record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-10-26.md),
the [October 27 performance-baseline record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-10-27.md),
the [October 28 threat-model record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-10-28.md),
the [October 29 readiness-inventory record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-10-29.md),
the [October 31 M4-packet record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-10-31.md),
the [November 1 dashboard-accessibility record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-01.md),
the [November 2 gate-review record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-02.md),
the [November 5 acceptance-evidence correction](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-05.md),
the [November 6 review-rehearsal record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-06.md),
the [November 7 milestone and reinspection record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-07.md),
the [November 8 missed-milestone and readiness record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-08.md),
the [November 10 exact-candidate nomination record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-10.md),
the [November 12 retained-evidence stabilization record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-12.md),
the [November 13 corrected-nomination record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-13.md),
the [November 15 archive-portability correction](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-15.md),
the [November 16 retained v3 evidence record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-16.md),
the [November 17 portable nomination/archive inspection record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-17.md),
the [November 18 defect-refresh record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-18.md),
the [November 19 refreshed-v4 record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-19.md),
the [November 20 retained-lineage record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-20.md),
the [November 21 Node 24 CI record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-21.md),
the [November 22 defect-refresh record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-22.md),
the [November 23 M4 preflight record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-23.md),
the [November 24 binder-handoff record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-24.md),
the [November 26 optimized-CI record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-26.md),
the [November 27 hosted-handoff record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-27.md),
the [November 28 M4 gate record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-28.md),
the [November 29 recovery record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-29.md),
the [November 30 security-stabilization record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-11-30.md),
the [December 2 CodeQL triage record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-12-02.md),
the [December 4 five-minute-demo record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-12-04.md),
the [December 5 runtime-surface record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-12-05.md),
the [December 6 paired-build record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-12-06.md),
the [December 7 runner-generation record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-12-07.md),
the [December 8 executive-decision record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-12-08.md),
the [December 9 decision-integrity record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-12-09.md),
the [December 12 launch-control record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-12-12.md),
the [December 13 evidence-verification record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-12-13.md),
the [December 14 packaging-isolation record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-12-14.md),
the [December 15 portfolio record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-12-15.md),
the [December 16 repository-governance record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-12-16.md),
the [December 17 bounded-input record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-12-17.md),
and the [December 18 workflow/readiness record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/daily/2026-12-18.md)
record scoped local, independent and hosted results. Do not infer a new
candidate's status from an earlier successful run.

**Acceptance state — December 18:** P0 scope (D-001–003) is approved by delegation.
P1 and P2 are conditionally accepted for continued development under the
[delegated decision record](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/reviews/2026-09-22-delegated-decisions.md). Leo's personal walkthroughs remain unperformed;
final product validation remains open. P3/P4/P5 remain in progress; P7 release preparation
now includes versioned performance, threat-model, readiness-inventory, bounded M4-packet,
one-command preparation/reinspection, validate-first packet materialization and exact-SHA
nomination controls. A combined read-only
lineage inspector checks every retained nomination/archive pair before identifying v4 as the
current engineering nominee, without its removed source directory.
The later development head uses reviewed Node-24-native action pins and enforces normal and
optimized full regressions, paired same-toolchain wheel byte checks and isolated installation in
hosted Python 3.11/3.12 matrices; it does not replace the v4 nominee.
The current program-head readiness inventory covers 139 requirements across 23 groups, six
guides and six open fixed/verified defects with zero declared release blockers.
Nominee `b6b6878` and its retained v4 archive truthfully embed the preceding 136/136 inventory,
the dated four-defect November 18 snapshot and zero declared release blockers; the program
head adds NOMINATE-008/009 and REHEARSAL-006 and is not a new nominee. Exact candidates `04606a4`, `594b03c` and
`9edce78` remain truthful historical nomination evidence. Current candidate `b6b6878` passed
its hosted matrices, fresh detached rehearsal and portable archive inspection and is
separately retained in v4. No M4, M5 or acceptance is granted. The October 17 M2 exact-candidate
disposition is sixty-two days late. M3 missed its November 7 baseline and is forty-one days late: the
engineering features and review inputs are verified, but
no Leo walkthrough or P3/P4/P5 disposition is recorded. The November 2 packet is retained as a
runbook, but its pinned candidate is historical; use the latest explicitly published full
SHA. Synthetic fixtures establish software behavior; authorized measured-data validation,
production deployment and certification are not claimed.

The November 28 baseline closed without the required sponsor validation or decision. M4 is
therefore **missed/pending** as of the November 29 reconciliation; it is not a failed candidate
and not approved. Engineering remains `ready for M4 review`, the baseline is unchanged, PR #1
remains draft/unmerged, and M5 reached December 12 without sponsor disposition and is now
**missed/pending**. Recovery starts with the corrected staged assisted review before any
candidate-bound change.

## When you can try it

All dates below are 2026 delivery targets, subject to the documented scope and reviews.

| Target | What Leo can test or review |
|---|---|
| Now | Complete local communications workflow, reports, handoff, and read-only dashboard |
| September 19 | M0 baseline; delegated scope decision recorded September 22 |
| October 3 | M1 baseline; P1 retained as conditionally accepted for progression |
| October 17 | M2 baseline missed; engineering candidate exists, exact disposition overdue |
| November 7 | M3 baseline missed; engineering features verified, walkthrough and phase dispositions pending (red) |
| November 28 | Baseline missed/pending; candidate ready, sponsor validation and decision absent |
| December 12 | Baseline reached/missed; staged session available, sponsor disposition absent |

The implemented dashboard lists sealed completed runs, exposes PASS/FAIL and synthetic
status, provides first-focus bypass navigation and contextual run-link names, shows failing
samples, and links canonical evidence, reports and handoff bundles. It is a local read-only
prototype, not a hosted multi-user service.

## Try the current foundation

Use Python 3.11 or newer. Clone the **development branch** to obtain the implementation:

```bash
git clone --branch magnum-opus/development https://github.com/lvlunario/project-chimera.git
cd project-chimera
python -m pip install .
chimera-demo
python -m examples.approval_demo
python -m examples.storage_demo
python -m examples.journal_demo
python -m examples.resume_demo
python -m examples.commit_recovery_demo
python -m examples.journal_export_demo
python -m examples.link_csv_demo
python -m examples.p2_approval_demo
python -m examples.fault_demo
python -m examples.report_demo
python -m examples.p34_candidate_demo
chimera verify-link examples/fixtures/link_margin_passed.csv \
  --threshold-db 3.0 --output /tmp/chimera-link-run
chimera serve-link /tmp/chimera-link-run --port 8765
chimera export-link /tmp/chimera-link-run --output /tmp/chimera-link-run.zip
chimera inspect-link /tmp/chimera-link-run.zip
mkdir -p /tmp/chimera-runs
cp -R /tmp/chimera-link-run /tmp/chimera-runs/passing
chimera serve-dashboard /tmp/chimera-runs --port 8765
```

Some demonstrations deliberately show failures to verify correct failure handling.
Follow the [P1 packet](https://github.com/lvlunario/project-chimera/blob/magnum-opus/development/docs/reviews/2026-09-15-p1.md)
for expected results and your 20–30-minute verification/validation walkthrough.

For detailed CLI, evidence and verdict commands, use the [manual](docs/MANUAL.md).
Maintainers run `python -m unittest discover -s tests -v` and
`scripts/verify_clean_install.sh`; neither publishes a package. On Linux, try
`python -m examples.ownership_demo` for the [ownership exercise](docs/MANUAL.md#database-ownership-guard-linux-prerequisite).

## How approvals work

**Verification:** Does the implementation meet its documented requirements?
**Validation:** Does the demonstrated workflow solve the intended engineering problem?

Each phase provides evidence, steps to try or observe, expected results, and a decision
record. Leo can **Approve**, **Approve with conditions**, **Request changes**, or **Defer**.
Passing tests do not constitute PM acceptance; no phase is accepted from silence.

Development uses Conventional Commits, versioned phase documentation, daily evidence
logs and weekly concept/demo reviews. AI-assisted implementation and independent AI
QA are identified separately from Leo's acceptance and personal engineering proficiency.
