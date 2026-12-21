# Magnum Opus program

## Product and audience
Chimera helps integration and test engineers run repeatable verification workflows,
trace results to requirements, and explain failures with preserved evidence.
Start with simulated engineering systems; introduce real hardware through explicit
adapters later. The initial vertical is communications-link verification.

## Roles
Program manager: Leo (project owner) — product priorities and milestone acceptance.
Implementation: AI-assisted development — architecture, code, tests, documentation.
The 100-developer framing expresses ambition, not actual staffing or throughput.

## Delivery phases
| Phase | Deliverable | Exit criteria | State |
|---|---|---|---|
| P0 | Charter and architecture | Scope, requirements, risks, development policy recorded and reviewed with Leo | Approved by delegation September 22 |
| P1 | Local execution core | Graph validation, failure propagation, evidence schema, CLI, package install and CI verified | Conditionally accepted for continued development September 22 |
| P2 | Durable execution | SQLite run storage; restart recovery and idempotency tested | Conditionally accepted for continued development September 22; bounded recovery limitations retained |
| P3 | Engineering adapters | Synthetic telemetry ingestion and deterministic fault injection with reference fixtures | In progress; strict CSV ingestion, deterministic faults, integrated operator path and exact-candidate acceptance preparation implemented; human validation pending |
| P4 | Verification evidence | Requirement mapping, reproducible JSON/HTML reports, missing-evidence detection | In progress; canonical reports, deterministic handoff, missing-evidence control and exact-candidate preparation implemented; overdue gate disposition pending |
| P5 | Operator product | API and accessible dashboard; end-to-end acceptance tests | In progress; API/dashboard, investigation views, handoff download, first-focus bypass/contextual run names, automated Chromium controls and operator worksheet implemented; manual-device, screen-reader and operator acceptance pending |
| P6 | AI assistance | Provider adapter, bounded permissions, evaluation dataset and measured baseline comparison | Planned |
| P7 | Release | Reproducible deployment, performance results, threat model, demo and operator guide | In progress; release controls implemented and candidate `be1012e` retained in v5; M4 and M5 missed/pending, sponsor decision and release authority absent |

Prototype delivery target: December 12, 2026 (Asia/Manila). See [dated roadmap](ROADMAP.md).
This supersedes the original undated plan. Dates are delivery targets; passing evidence and
Leo's recorded acceptance control gate closure. Report forecast slips promptly.
P6 AI assistance is a stretch goal after prototype-critical P1–P5 and P7 work.
See [manual](MANUAL.md) and [quality plan](QUALITY.md) for participation and release policy.
AI assistance cannot decide that missing evidence is a passing verification.

## Work policy
- Read current repository instructions, branch head, PR and logs before every session.
- Deliver one bounded, useful increment with appropriate tests.
- Use Conventional Commits: feat(core), fix(core), test(core), docs(program), ci(test).
- Commit only completed changes with actual timestamps. Do not fabricate activity,
  developers, test outcomes, reviews, or the owner's personal work.
- Update docs/daily/YYYY-MM-DD.md in Asia/Manila with goal, changes, verification,
  unresolved risks, and next task. Include available commit/PR references.
- Keep acceptance criteria and phase state current. Do not silently expand scope.
- Preserve user edits and history. Never force-push. Resume the development branch
  while its PR is open; once merged, create the next phase branch from current main.
- A blocked session reports the concrete blocker; empty commits are not progress.
- Avoid paid infrastructure and live hardware operations until separately authorized.

## Next tasks
Current direction, December 21: the October 17 M2 exact-candidate disposition is sixty-five
days late. M3 missed its November 7 baseline and is forty-four days late because no Leo walkthrough,
manual-device/screen-reader observation or separate P3/P4/P5 disposition is recorded. This is
a schedule slip, not an engineering blocker and not implied acceptance. The
[November 2 weekly review](reviews/2026-11-02.md) remains the 25–30 minute runbook, but its
pinned SHA is historical. Record actual operator and accessibility observations for the
bounded dashboard tracked in [issue #19](https://github.com/lvlunario/project-chimera/issues/19)
before P5 acceptance; keep P3/P4/P5 pending.

The separately retained v5 engineering record nominates exact commit
`be1012e313aaa7a5429e910741410ff715163c49` for M4 review only. Its deterministic archive and
hosted Test matrices incorporate the issue #51/#52 regular-file input corrections and the dated
six-defect snapshot. v1-v4 remain immutable. This does not record sponsor observation or grant
P3/P4/P5, D-004–006, M4, M5, merge, tag, release, deployment, certification or acceptance
authority. The next highest-value action remains the prepared two-root M5 session beginning with
actual pre-M4 observations; refresh connected defect state again at disposition time.

M5 reached its December 12 baseline without the required sponsor observations, phase/M4
dispositions or final response and is therefore missed/pending, not accepted. Issue #46 corrects
the acceptance runbook's single-checkout tool disappearance and circular M4 activation gate with
a staged two-root preflight. Engineering preparation may continue, but no tag, merge, release or
acceptance may be inferred from the corrected launch controls.

Issue #49 adds a recruiter-facing case study over existing verified evidence. Its contract keeps
dated metrics, local links, package metadata and authority boundaries aligned. This improves
portfolio discoverability without changing retained v4, performing sponsor validation, or
authorizing merge, tag, release or deployment.

Issue #50 adds tested contribution and vulnerability-intake policies. They align onboarding,
verification, traceability, evidence preservation, safe reporting and disclosure boundaries with
the pre-alpha repository without changing runtime behavior, retained v4 or authority. Issue #51's
program-head correction now classifies opened telemetry and fault-plan descriptors before reading,
so FIFO, device and directory inputs fail promptly without operator output. It is verified pending
PR integration, not part of retained v4 and not a new nominee; any successor still requires a
matching rehearsal, archive, hosted evidence and separate nomination.

Issue #52 applies the same opened-descriptor regular-file contract to declarative workflow input.
FIFO, directory and device inputs now fail before parsing or evidence output, while regular-file
symlinks and existing JSON behavior remain compatible. The current readiness manifest was
refreshed from the connected listing to six open fixed/verified defects (#4, #14, #25, #28, #51
and #52), none declared a release blocker. This prepares an honest successor input; it does not
nominate the program head or alter retained v4.

P7's first retained engineering nominee is now historical. Exact candidate
[`04606a4`](https://github.com/lvlunario/project-chimera/commit/04606a4b87c270fdce37fd3673ec18c74af82a54)
passed the connected
[push matrix](https://github.com/lvlunario/project-chimera/actions/runs/42602816452) and
[PR-integration matrix](https://github.com/lvlunario/project-chimera/actions/runs/42602825660)
on Python 3.11, Python 3.12 and Chromium. The strict
[nomination record](m4-candidate-nomination-v1.json), tracked in
[issue #27](https://github.com/lvlunario/project-chimera/issues/27), binds those runs and the
generated PR merge commit to a freshly reinspected rehearsal, receipt and packet. Its state is
only `nominated_for_m4_review`: D-004–006, P3/P4/P5, M4/M5 and human acceptance remain pending.
An earlier candidate `b3920b4` was rejected by both hosted matrices because a Python 3.11 test
asserted one version-specific JSON error phrase; `04606a4` corrected the assertion without
weakening controlled fail-closed behavior.

On November 12, full-suite load exposed [issue #28](https://github.com/lvlunario/project-chimera/issues/28):
the packet correctly emitted a namespaced string performance blocker, but the rehearsal receipt
validator accepted only integers. The control failed closed and granted no authority, yet could
not retain the documented coherent blocked directory. Engineering corrected the contract and
added deterministic passing/failed-performance regressions. Because this changes candidate-bound
release tooling, `04606a4` remains truthful historical evidence but is no longer the current
corrected nominee.

Superseding exact candidate
[`594b03c`](https://github.com/lvlunario/project-chimera/commit/594b03c2a7fcd62548d9eea8b3f7a73f8584555d)
passed [push matrix 43204189209](https://github.com/lvlunario/project-chimera/actions/runs/43204189209)
and [PR-integration matrix 43204197660](https://github.com/lvlunario/project-chimera/actions/runs/43204197660):
343 tests on each Python 3.11/3.12 job, clean-install and complete-packet controls, plus 2/2
Chromium journeys. PR CI tested generated merge commit `0dbedb0e`. A clean detached checkout
then produced and reinspected receipt `5538da4…db7ff` and packet `c9d8ebf…745da` with the real
performance workload and no release blocker. The separately retained
[v2 nomination](m4-candidate-nomination-v2.json) content-binds those results. Its state remains
only `nominated_for_m4_review`; it does not grant P3/P4/P5, M4/M5 or human acceptance.

November 14–15 archive stabilization was deliberately newer than that nomination. Implementation
[`2b8c40c`](https://github.com/lvlunario/project-chimera/commit/2b8c40cbc88c8ba07e644f209562e873b3e3881d)
added deterministic portable rehearsal retention. Its first PR matrix
([43586424963](https://github.com/lvlunario/project-chimera/actions/runs/43586424963))
exposed Linux runner inode reuse during an adversarial output replacement: the archive control
failed closed, but cleanup could remove the unrelated replacement. Correction
[`a67e847`](https://github.com/lvlunario/project-chimera/commit/a67e84779a802c76c4751a2bf749122e427d566a)
keeps the published inode open through revalidation and cleanup and passed both
[push matrix 43704108066](https://github.com/lvlunario/project-chimera/actions/runs/43704108066)
and [PR-integration matrix 43704111295](https://github.com/lvlunario/project-chimera/actions/runs/43704111295),
with 348 tests on each Python job, clean-install/archive controls and 2/2 Chromium journeys.
This verified the transport correction but did not itself supersede `594b03c`.

On November 16, exact candidate
[`9edce78`](https://github.com/lvlunario/project-chimera/commit/9edce78f8fc2b2033eefe78421c475a8cbc62ce0)
was regenerated from a clean detached checkout after its successful
[push matrix 43704861279](https://github.com/lvlunario/project-chimera/actions/runs/43704861279)
and [PR-integration matrix 43704864823](https://github.com/lvlunario/project-chimera/actions/runs/43704864823).
The rehearsal produced receipt `46b35d0…0605`, packet `c2f7b5d…e2d` and a deterministic
767,529-byte archive with SHA-256 `638bbb07…c2cc`; all controls were complete with no declared
release blocker. The separately retained [v3 nomination](m4-candidate-nomination-v3.json) and
[portable archive](evidence/chimera-m4-review-9edce78.zip), tracked in
[issue #30](https://github.com/lvlunario/project-chimera/issues/30), supersede v2 as engineering
evidence without granting P3/P4/P5, M4/M5 or human acceptance. A later candidate change still
requires new matching hosted evidence, rehearsal, archive and nomination.

Stabilization directly regression-checks all four retained nomination records' canonical
bytes, embedded hosted-CI identities, exact receipt/packet hashes, change policies and
still-pending authority. For v3 and v4 it also portably reinspects each separately retained
archive and cross-checks the candidate, receipt and packet. This prevents an in-place evidence edit
from passing branch CI; it does not authenticate the producer or decide the gate.

November 17 stabilization, tracked in
[issue #31](https://github.com/lvlunario/project-chimera/issues/31), exposes that v3
cross-check as a read-only operator command. `inspect-archive` needs neither the removed
source rehearsal directory nor Git state: it reuses the bounded archive inspector and then
requires the canonical nomination's candidate, full rehearsal identities, dated defect
snapshot/age, hosted-CI evidence and pending authority to agree. This is portable integrity
inspection of the existing nominee, not a new nomination or gate decision.

On November 19, exact tested candidate
[`b6b6878`](https://github.com/lvlunario/project-chimera/commit/b6b6878a3c4fdc700683508a19b5a5bc2e178671)
was regenerated from a clean detached checkout after successful
[push matrix 44291039769](https://github.com/lvlunario/project-chimera/actions/runs/44291039769)
and [PR-integration matrix 44291051452](https://github.com/lvlunario/project-chimera/actions/runs/44291051452).
The rehearsal produced receipt `d3ebb94…e80fd`, packet `28618c4…c1f3b` and a deterministic
774,686-byte archive with SHA-256 `9122615…1646`; all controls were complete with no declared
release blocker. The separately retained [v4 nomination](m4-candidate-nomination-v4.json) and
[portable archive](evidence/chimera-m4-review-b6b6878.zip), tracked in
[issue #32](https://github.com/lvlunario/project-chimera/issues/32), supersede v3 as engineering
evidence without changing it or granting P3/P4/P5, M4/M5 or human acceptance.

The current program-head readiness inventory covers 139 declared requirements across 23 groups,
six guides with 53 required headings, six open fixed/verified defect issues and zero declared
release blockers in its dated December 18 snapshot. Nominee `be1012e` and its immutable v5
archive embed that inventory and snapshot. Its read-only lineage command validates all three
retained archive pairs before identifying v5 as current. Historical v3/v4 remain unchanged.
Snapshot age is arithmetic evidence, not trusted time or a freshness decision.
Refresh all defects again at the actual M4 disposition. Performance, threat-model, readiness,
bounded packet and one-command
rehearsal controls remain synthetic/local-prototype evidence; they do not prove physical-radio
behavior, producer identity, security certification or operator acceptance.

November 21 CI stabilization, tracked and completed in
[issue #34](https://github.com/lvlunario/project-chimera/issues/34), replaces the Node-20-based
checkout/setup pins with reviewed full-SHA `actions/checkout` v5.1.0 and
`actions/setup-python` v6.3.0 releases whose exact upstream metadata declares Node 24. A new
regression fixes those commit/tag pairs in both jobs and retains disabled checkout credentials.
Fresh push and PR-integration matrices passed without the prior forced-runtime warning. This
later program head is not a new M4 nominee; v4 and candidate `b6b6878` remain immutable.

November 22 program-head reconciliation refreshed READINESS-002 from the connected open-issue
listing and issue records without changing the four-defect inventory or blocker dispositions.
The retained v4 nomination/archive and its November 18 snapshot remain immutable; this newer
offline inventory is preparation for M4 review, not an M4 decision or silent candidate change.

The [November 23 M4 engineering preflight](reviews/2026-11-23-m4-engineering-preflight.md)
rechecked both retained archive pairs, freshly inspected candidate `b6b6878`'s connected push
and PR-integration job logs, confirmed the same four connected `Defect:` issues and reproduced
the full exact-candidate suite, clean wheel, complete rehearsal and portable archive from a
new detached checkout. No engineering release blocker was found. The transient regenerated
artifacts were removed and did not replace v4; this is an AI-assisted dry run, not a weekly
meeting, human observation or gate decision.

November 24 handoff stabilization, tracked in
[issue #35](https://github.com/lvlunario/project-chimera/issues/35), closes the manual-unzip gap
between the retained archive and its embedded M4 packet. The archive inspector now completes the
full outer/rehearsal validation before privately staging and independently validating the packet,
then delegates persistent output to the packet's existing new-directory, outside-checkout,
no-overwrite extractor. The retained archive, nomination and exact candidate are unchanged; this
later program-head tool is not a new nominee or gate result.

November 26 CI stabilization, tracked in
[issue #36](https://github.com/lvlunario/project-chimera/issues/36), makes the complete optimized
regression a hosted control on Python 3.11 and 3.12 instead of local evidence only. Fresh push
and PR-integration matrices passed 355 normal and 355 optimized tests in every Python job plus
exact rehearsal, retained-lineage, clean-install and Chromium controls. This workflow-only
program head is not a new candidate, nomination or gate result.

November 27 CI stabilization, tracked in
[issue #37](https://github.com/lvlunario/project-chimera/issues/37), exercises the exact retained
v4 binder materialization in both hosted Python jobs after lineage inspection and before clean
install. Fresh push and PR-integration matrices passed 356 tests normally and optimized on each
Python version plus the packet handoff and Chromium controls. The
[M4 disposition aid](reviews/2026-11-27-m4-disposition-readiness.md) recommends `ready for M4
review; not approved`; actual observations and authority remain controlling.

The [November 28 gate checkpoint](reviews/2026-11-28-m4-gate-disposition.md) recorded engineering
`ready for M4 review` but M4 not achieved/pending at 18:07 Asia/Manila. The
[November 29 reconciliation](reviews/2026-11-29-m5-recovery-plan.md) now records the baseline
**missed/pending** because required sponsor observations and authority remained absent at day
close. This is a governance/validation gap, not a failed candidate. M5 December 12 is thirteen
days away and at risk. Recovery keeps feature scope frozen and starts with the existing assisted
review; record actual observations and separate phase/M4 decisions on their real date, and do
not backdate, infer approval or silently replace the nominee.

November 29 CI stabilization, tracked in
[issue #38](https://github.com/lvlunario/project-chimera/issues/38), pins the hosted wheel-build
tools without narrowing the public build compatibility floor. Push run 46252471070 and PR run
46252474850 passed Python 3.11/3.12 normal and optimized suites, exact rehearsal, retained
lineage, v4 packet materialization, clean-wheel install and Chromium. These pins reduce resolver
drift but do not provide artifact authenticity, hermetic builds, attestations or an SBOM.

November 30 security stabilization, tracked in
[issue #39](https://github.com/lvlunario/project-chimera/issues/39), adds pinned Python CodeQL
`security-extended` analysis with explicit minimum permissions and workflow-contract tests.
Implementation push/PR runs 46398128359 and 46398138125 completed analysis and SARIF upload;
standard push/PR runs 46398128097 and 46398138148 passed all existing controls. This is
supplemental static analysis, not a claim of vulnerability absence or acceptance.

December 7 CI stabilization, tracked in
[issue #43](https://github.com/lvlunario/project-chimera/issues/43), replaces the remaining
`ubuntu-latest` alias with the explicit Ubuntu 24.04 generation already used by Chromium and
CodeQL. A workflow-contract regression locks both standard jobs to that label. This prevents a
silent major-generation migration; it does not make the hosted image immutable or provide
hermeticity, provenance, signing, attestation or an SBOM.

The [December 8 M5 executive decision brief](reviews/2026-12-08-m5-executive-decision-brief.md),
tracked in [issue #44](https://github.com/lvlunario/project-chimera/issues/44), reconciles exact
retained nominee `b6b6878…178671` with the later verified program head without silently
superseding it. The 10–15 minute governance triage offers review-v4, generate-a-new-candidate or
defer paths while leaving every sponsor observation and decision pending. It does not replace the
full M4 walkthrough or create merge, tag, release or deployment authority.

The [December 9 M5 acceptance session](reviews/2026-12-09-m5-acceptance-session.md), tracked in
[issue #45](https://github.com/lvlunario/project-chimera/issues/45), adds a versioned pending
[sponsor record](m5-decision-record-v1.json) and fail-closed inspector. It blocks candidate
substitution, incomplete M4-to-M5 transitions and acceptance with missing scenarios while
preserving every current decision as pending. Record coherence is not sponsor authentication,
trusted time, acceptance, release or deployment authority.

The December 12 launch-control correction, tracked in
[issue #46](https://github.com/lvlunario/project-chimera/issues/46), keeps the program validator
and exact candidate in distinct clean roots, reports the next permitted stage, repeats Git/root
identity checks and requires each conditional disposition to be covered by an owned action's
exact decision IDs. It fixes session execution and decision-integrity defects without performing
the human session or altering retained v4.

The December 13 evidence-integrity increment, tracked in
[issue #47](https://github.com/lvlunario/project-chimera/issues/47), verifies every performed
scenario's referenced local bytes beneath one explicit outside-checkout root and makes that check
mandatory in preflight after scenario activity. Descriptor-relative no-follow traversal, bounded
regular-file reads, digest checks and live identity rechecks close the prior reference-only gap.
This establishes local path/content agreement only; M4/M5, producer/reviewer identity, trusted
time, scenario semantics, tag, merge, release and deployment authority remain absent.

The December 14 packaging-isolation correction, tracked in
[issue #48](https://github.com/lvlunario/project-chimera/issues/48), moves runtime-surface wheel
builds from shared checkout state into private source/output roots and permanently overlaps two
contract-verified builds. It closes the demonstrated normal/optimized same-worktree test race
without changing package contents, retained v4 or any gate. This is cooperating test isolation,
not hermeticity, provenance, runtime concurrency or release authority.

The [December 2 alert triage](reviews/2026-12-02-codeql-alert-triage.md) records four identical
`py/overly-permissive-file` annotations in test-only `os.open` race wrappers. Commit `3241f62`
replaces the copied `0o777` default with an omission sentinel, preserving every omitted/explicit
mode call shape. Fresh push/PR CodeQL and standard matrices passed. Issue #39 remains open only
until the authenticated alert inventory confirms GitHub has closed the four findings; no zero-alert
or security-certification claim is inferred.

The deterministic P4 handoff work is tracked in
[issue #20](https://github.com/lvlunario/project-chimera/issues/20).
[Delegated decisions](reviews/2026-09-22-delegated-decisions.md)
supersede historical pending-P0/P1/P2 statements below. Personal walkthroughs are unperformed;
final acceptance remains separate. Do not reopen P0/P1/P2; new P5 interface recommendations
are in the [September 28 weekly review](reviews/2026-09-28.md).

Historical implementation sequence:
1. Completed-run evidence, boolean-check verdict classification and versioned requirement
   bindings are implemented. The communications vertical now also binds input/configuration
   provenance and durable artifacts; generalized authenticated provenance remains outside
   the prototype boundary.
2. Packaging and Python 3.11/3.12 CI are implemented and verified on the development
   branch; retain their evidence for P1 integration and final gate review.
3. Strict declarative CLI workflow input is implemented, independently reviewed and
   verified on the published Python 3.11/3.12 CI head; retain its gate evidence.
4. September 15: the requirement-binding interface is versioned and serializable separately
   from schema-v1 run evidence (issue #10). The consolidated [P1 packet](reviews/2026-09-15-p1.md)
   and executable review controls are prepared (issue #11); inspect their candidate CI
   and obtain Leo's actual verification/validation disposition before gate closure.
5. Add durable run storage before concurrency/retries; close P1 only after all exit
   criteria pass.
6. September 15: [P2 storage/restart contract](STORAGE.md) and
   [issue #12](https://github.com/lvlunario/project-chimera/issues/12) define planned
   atomic artifacts, journaling and conservative recovery. Next implementation:
   completed-run/binding SQLite repository is implemented September 16 with
   rollback/conflict/reopen tests. A separate, lifetime-owned per-task journal and
   inspect-only recovery are implemented September 19. September 20 adds explicit
   pending-only resume while refusing every unknown running task. Creation, task
   transition, finish, inspection and resume-claim reconciliation is implemented
   September 20. Completed-journal schema-v1 export is also implemented. September 21
   adds strict communications CSV identity/ingestion and a durable failed-verdict path,
   followed by versioned failing-sample JSON reports and passing/malformed reference
   controls. The combined P2 executable walkthrough and approval packet are prepared
   September 22; exact-candidate verification and Leo's response remain before gate
   closure. September 22 adds deterministic sample-replacement fault plans; September 23
   adds canonical reopened-evidence JSON plus self-contained HTML presentation. September 27
   adds the integrated `verify-link` local operator entry point with conservative resume
   and a read-only, loopback-only API that cross-validates completed artifacts before
   presentation. September 28 adds the bounded multi-run dashboard and loopback HTTP
   acceptance controls; September 29 adds a deterministic ZIP handoff whose manifest and
   enclosed artifacts are independently revalidated. Browser/operator and phase-gate
   evidence remain P3/P4/P5 work. September 30 adds counted keyboard investigation views
   as presentation-only projections without changing the canonical API snapshot.
   These slices do not close P2, P3, P4 or P5.
7. September 16: Linux local-file lifetime ownership primitive implemented as a
   bounded prerequisite for RECOVER-005. September 19 runner integration holds this
   guard from plan creation through callbacks and terminal commits; September 20 resume,
   reconciliation and export paths use the same boundary. No recovery gate closes from
   these bounded slices alone.

## Risks
Trusted task functions execute in-process and can hang, mutate state or access the host.
The prototype is not a sandbox. There is no timeout, cancellation, general adapter retry,
concurrency, production web service or production isolation yet. A local read-only dashboard
exists. Bounded resume applies only to tasks
durably proven pending; running/unknown work is never retried. Synthetic demonstrations
must remain labeled synthetic; they do not establish physical-system performance.

## Phase approval instructions

Use the [phase approval guide](APPROVALS.md) for P0–P7 verification and validation checklists,
required evidence, walkthroughs, expected results and decision records.
Each phase packet must include these checks and candidate-specific runnable instructions.
Engineering verification and Leo's acceptance are tracked separately; no phase is
accepted from silence or from a test count alone.
