# Chimera engineering case study

## Executive snapshot

Chimera is a local engineering-verification platform that turns controlled test inputs into
durable requirement verdicts, independently inspectable evidence and a read-only investigation
experience. It demonstrates how Leo directs an AI-assisted, cross-functional product-development
program with independent role-based reviews; it does not imply a staffed human organization.

The project is a **pre-alpha engineering prototype** on an unmerged development branch. The
[five-minute demo](DEMO.md) is the fastest proof path: create one PASS and one controlled FAIL,
inspect a self-verifying handoff independently, then investigate both runs in the local dashboard.

## Engineering problem

Verification tools often blur three different questions: did the procedure execute, did the
requirement pass, and can another engineer trust the result they received? Chimera keeps those
questions separate. A check can execute successfully and still produce a valid engineering FAIL;
the evidence can then be reopened, assessed, reported, handed off and displayed without rerunning
the original procedure.

The initial user is an integration or test engineer working with communications-link data. The
same architecture is intended to support other typed engineering adapters later, without turning
workflow input into arbitrary code execution.

## Product and architecture

The implemented vertical is:

`strict input -> journaled execution -> immutable evidence -> requirement verdict -> canonical report/storage -> validated handoff/dashboard`

- A dependency-aware Python engine validates the full graph before execution and preserves
  deterministic scheduling.
- Strict CSV, workflow and fault-plan boundaries reject ambiguous or unsupported input.
- A Linux-owned task journal and atomic SQLite repository support conservative recovery and
  immutable completed artifacts.
- Requirement bindings are versioned separately from run evidence, so interpretation remains
  explicit and reproducible.
- Canonical JSON drives the self-contained HTML report, deterministic ZIP handoff and read-only
  loopback dashboard; those views cross-validate evidence rather than recalculate truth.
- Exact-candidate performance, threat, readiness and review records keep machine verification
  distinct from human acceptance.

The detailed rationale is in the [architecture decisions](ARCHITECTURE.md), while the
[requirements](REQUIREMENTS.md), [quality plan](QUALITY.md), [program record](PROGRAM.md) and
[roadmap](ROADMAP.md) show how intent, verification and delivery state remain traceable.

## Representative workflow

1. Import timestamped link-margin CSV and an optional deterministic fault plan.
2. Execute typed checks through the operator command and preserve the task journal, exact input
   SHA-256 identity and failing-sample findings.
3. Reopen the completed artifacts and assess versioned requirement bindings without rerunning
   callbacks.
4. Produce canonical JSON/HTML reports and a deterministic, self-verifying handoff bundle.
5. Independently inspect the bundle or use the read-only local dashboard to compare runs and
   investigate evidence.

See the [operator manual](MANUAL.md) for the full product model and the
[five-minute demo](DEMO.md) for executable commands and expected results.

## Leadership and delivery

Representative decisions show systems and program leadership, not just feature output:

- **Separate execution from engineering verdict.** A Boolean `False` is a completed check with a
  failing requirement, not a crashed procedure; useful handoff work may still continue.
- **Make evidence canonical.** Reports, storage, handoff and dashboard paths reopen and
  cross-check the same artifacts instead of silently recomputing them.
- **Keep presentation outside the trust core.** The dashboard is read-only, GET-only and bound
  to IPv4 loopback; invalid packages remain visible for diagnosis but are non-routable.
- **Fail closed while retaining history.** Candidate evidence is superseded with a new record,
  never rewritten to hide a defect or imply a gate decision.
- **Separate readiness from authority.** Machine-verifiable controls can prepare a decision, but
  they cannot record Leo's observations or convert silence into acceptance.
- **Remove shared build state.** After diagnosing a concurrent setuptools staging race, packaging
  tests moved to private source/output roots instead of adding a checkout lock.

Work is delivered as issue-scoped increments with conventional commits, dated decision records,
independent specialist reviews, negative-path tests and hosted verification. The
[December 15 program record](daily/2026-12-15.md) links this presentation increment to issue #49.
The root [contribution guide](../CONTRIBUTING.md) and [security policy](../SECURITY.md) make
participation, verification, evidence preservation and safe vulnerability intake explicit.

## Verified evidence

These are dated, scoped engineering results—not release claims:

- At the December 14 program head, the integrated tree passed **421/421 tests normally and
  421/421 under optimized Python**; both complete suites also passed concurrently after build
  isolation. The exact commands and limits are in the
  [December 14 verification record](daily/2026-12-14.md).
- Hosted gates exercise Python 3.11, Python 3.12, headless Chromium and pinned Python CodeQL
  `security-extended` analysis on explicit Ubuntu 24.04 runners. The
  [quality plan](QUALITY.md) defines what those controls do and do not establish.
- The current program-head readiness inventory covers **139 requirements across 23 groups**.
  The retained v4 candidate truthfully contains its earlier **136-requirement** inventory; later
  program-head hardening did not silently rewrite it. See the
  [current inventory](release-readiness-v1.json) and [retained v4 record](m4-candidate-nomination-v4.json).
- Package metadata declares **zero runtime dependencies** and two console commands. A versioned
  runtime-surface contract verifies wheel members, metadata, entry points, dependency boundary,
  public API and RECORD integrity.
- Within one declared same-host-interpreter, pinned-toolchain context, distinct-root builds
  produced byte-identical 63,330-byte wheels on December 14. This is bounded repeatability, not
  universal reproducible-build or supply-chain certification.

## Failure investigations

Three corrections illustrate the engineering method:

- **Concurrent metadata-only wheel.** Simultaneous normal and optimized suites shared setuptools
  `build/` and `.egg-info` staging. One process observed valid metadata with package members
  missing. Private copied source roots, separate outputs, deliberately overlapping builds and a
  checkout non-mutation assertion removed the shared state and permanently repeat the topology.
- **Evidence reference without evidence bytes.** The M5 record originally validated the shape of
  performed-scenario references but not the referenced files. Descriptor-relative, no-follow,
  bounded reads now bind every performed scenario to matching local bytes before preflight can
  advance.
- **Archive replacement cleanup race.** A Linux runner reused a removed archive inode during an
  adversarial replacement test. Holding the original descriptor through revalidation and cleaning
  up only the matching regular file prevented removal of an unrelated replacement.

In each case the control failed closed, the root cause became a regression contract, and retained
historical evidence was not rewritten.

## Boundaries and non-claims

- Demonstrations use **deterministic synthetic fixtures**, not measured radio data or hardware;
  physical RF validation remains pending.
- SHA-256 and manifests establish byte identity and internal agreement, not authorship,
  acquisition authenticity, calibration, producer authentication or trusted time.
- The dashboard is a **local read-only prototype** for one authorized operator on one trusted
  local host. It has no authentication, TLS, remote access or multi-user isolation.
- Inputs must contain no secrets or personal data. Chimera provides no redaction, encryption or
  confidentiality guarantee; trusted Python callbacks run in-process without sandboxing.
- CodeQL and automated tests are engineering evidence, not proof of vulnerability absence,
  penetration testing or security certification. Headless Chromium checks do not replace manual
  device, screen-reader or WCAG validation.
- Retained candidate `b6b6878...178671` is distinct from the later program head. P3/P4/P5 and
  M4/M5 remain pending; this is not sponsor acceptance, release approval, merge, tag or deployment
  authorization. No production service or physical validation is claimed.

The local-prototype threat boundary and residual risks are recorded in the
[versioned threat model](threat-model-v1.json), and the current candidate-path options remain in
the [M5 executive decision brief](reviews/2026-12-08-m5-executive-decision-brief.md).

## Five-minute demo

Run the [five-minute portfolio demo](DEMO.md) from Python 3.11 or newer. It demonstrates the
most important claim directly: procedure success, requirement outcome and inspectable evidence
remain distinct and agree across CLI, handoff and dashboard views.

## Interview talking points

- **A difficult defect:** how a metadata-only wheel exposed shared build staging, why private
  roots were preferable to a lock, and how the regression proves checkout non-mutation.
- **Designing for trust:** why canonical evidence is reopened rather than recomputed, why hashes
  are integrity rather than provenance, and why inconsistent artifacts fail closed.
- **Leading delivery:** how requirements, issues, decisions, test evidence and candidate lineage
  stay connected while sponsor acceptance remains a separate authority.

Resume-ready summary: designed, implemented and hardened a dependency-free Python verification
platform with durable evidence, requirement traceability, deterministic handoff, recovery,
automated keyboard and responsive-layout checks and layered release controls; verified the
December 14 branch head
with 421-test normal/optimized suites and Python 3.11/3.12, Chromium and CodeQL hosted gates.
