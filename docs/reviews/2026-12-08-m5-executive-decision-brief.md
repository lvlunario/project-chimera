# M5 executive decision brief — December 8, 2026

## Executive status

M5 remains December 12, four days away and at risk. Engineering scope is frozen. M4 is
missed/pending because the required sponsor observations and decisions have not been recorded;
this is not a failed-candidate finding. This brief supports a 10–15 minute governance triage. It
does not replace the existing 20–30 minute M4 walkthrough or the final M5 acceptance scenarios.

Engineering recommendation: choose one candidate path today, then use the existing full review
controls for that exact candidate. Silence is not approval.

## Candidate versus program head

| Identity | Exact commit | Status |
|---|---|---|
| Retained v4 engineering nominee | `b6b6878a3c4fdc700683508a19b5a5bc2e178671` | Nominated for M4 review; unchanged; all human and gate authority pending |
| Verified pre-brief program evidence head | `39e59ccb6d5798ed8e1a3ca83bbf707407bad490` | **Not nominated**; contains later program-head hardening |

The [v4 nomination](../m4-candidate-nomination-v4.json) and retained
[review archive](../evidence/chimera-m4-review-b6b6878.zip) bind the first identity. The second
identity includes later controls, but those changes cannot silently enter v4's acceptance
evidence. Publishing this documentation creates a later documentation head; it does not nominate
that head or change either identity above. The content-bound
[program-head evidence record](../m5-program-head-evidence-v1.json) preserves the observed
candidate ancestry and successful hosted-run metadata behind the second row.

## Evidence since nomination

The items below are verified on later program heads and are **not included in retained v4**.

| Date | Later hardening | Evidence and remaining boundary |
|---|---|---|
| Dec. 2 | CodeQL finding remediation | [Triage record](2026-12-02-codeql-alert-triage.md); issue [#39](https://github.com/lvlunario/project-chimera/issues/39) remains open pending authenticated repository-wide alert status and inventory confirmation |
| Dec. 4 | Five-minute product journey | [Demo](../DEMO.md) and [daily evidence](../daily/2026-12-04.md); demonstration is not sponsor acceptance |
| Dec. 5 | Installed-runtime surface contract | [Daily evidence](../daily/2026-12-05.md); packaging allowlist is not an API promise, provenance or signature |
| Dec. 6 | Same-context wheel byte repeatability | [Daily evidence](../daily/2026-12-06.md); not cross-platform reproducibility or authenticity |
| Dec. 7 | Explicit Ubuntu 24.04 runner generation | [Daily evidence](../daily/2026-12-07.md); hosted images remain mutable |

The pre-brief head passed [push tests](https://github.com/lvlunario/project-chimera/actions/runs/47804564767),
[PR tests](https://github.com/lvlunario/project-chimera/actions/runs/47804574436),
[push CodeQL](https://github.com/lvlunario/project-chimera/actions/runs/47804564764) and
[PR CodeQL](https://github.com/lvlunario/project-chimera/actions/runs/47804574538). These are
machine evidence for the program head, not human validation, a zero-alert inventory or evidence
that later controls belong to v4.

## 10–15 minute assisted session

1. **Two minutes — identity and boundary.** Confirm the retained nominee and program-head rows
   above describe different commits. Review the [November 29 recovery plan](2026-11-29-m5-recovery-plan.md).
2. **Five minutes — product understanding.** Follow the [five-minute demo](../DEMO.md) or review
   its verified PASS/FAIL, handoff and dashboard journey.
3. **Three minutes — retained evidence access.** From the repository root, materialize the
   retained packet into a new directory:

   ```bash
   python -B -m examples.release_review_archive inspect \
     docs/evidence/chimera-m4-review-b6b6878.zip \
     --extract-packet-to /tmp/chimera-m4-v4-packet
   ```

   Use the [November 27 assisted M4 review](2026-11-27-m4-disposition-readiness.md) for the full
   20–30 minute walkthrough, the [November 28 gate record](2026-11-28-m4-gate-disposition.md) for
   the missed/pending boundary, and the [approval guide](../APPROVALS.md) for allowed responses.
4. **Up to five minutes — choose the next path.** Record one choice and schedule or perform the
   corresponding full review. Do not fill phase or gate decisions without actual observation.

After a candidate is selected and M4 is validly approved, use the tested
[M5 acceptance session](2026-12-09-m5-acceptance-session.md) and fail-closed
[pending decision record](../m5-decision-record-v1.json). Record validation prevents
contradictory state; it does not supply the missing human decision.

## Sponsor decision record

Reviewer/participants: pending

Observation date (Asia/Manila): pending

Method/environment: pending

Operator walkthrough: NOT PERFORMED

Manual device observation: NOT PERFORMED

Screen-reader observation: NOT PERFORMED

Candidate choice: pending

D-004 response: pending

D-005 response: pending

D-006 response: pending

P3 decision: pending

P4 decision: pending

P5 decision: pending

Residual-risk disposition: pending

M4 decision: pending

M5 decision: pending

Conditions/actions/owners/dates: pending

Verbatim sponsor response: pending

## Available choices

### A. Review and disposition retained v4

Use the unchanged retained archive and full M4 walkthrough. Record actual observations and
separate P3/P4/P5, risk and M4 decisions. Later hardening remains outside this candidate.

### B. Request a superseding candidate

Direct engineering to select an exact later commit and create a separately generated,
rehearsed, hosted-tested, retained and nominated superseding candidate. A new candidate requires
fresh rehearsal, both hosted matrices, archive publication, nomination and full review; this
brief cannot substitute for any of them.

### C. Defer

Keep M4 missed/pending and M5 pending/at risk. Record the reason, owner and next decision date.
Do not move the baseline or infer acceptance from silence.

## Authority and non-claims

This brief cannot perform or prove the walkthrough, accept residual risk, decide a phase or gate,
nominate or supersede a candidate, authenticate authorship or trusted time, establish a
repository-wide zero-alert state, or grant human acceptance. Passing tests and static analysis
support a decision; they do not make it.

This brief cannot merge PR #1, create a tag, release, deploy, close integration-held issues,
infer approval or backdate a decision. M5 scenarios cannot proceed, and M5 acceptance cannot be
recorded, until an exact candidate is selected, M4 is approved or approved with conditions, and
the M5 scenarios are actually performed.

The unprotected development branch, issue #39 alert disposition, measured-data validation,
manual-device and screen-reader observations, and sponsor authority remain explicit residuals.

## Leadership evidence

Chimera's program record demonstrates requirements traceability, exact-candidate configuration
control, independent QA, risk and defect registers, retained content-bound supersession history,
tested release controls, truthful milestone reporting and recovery planning. Those are engineering-management
artifacts; they do not claim Leo personally performed an observation that remains unrecorded.
