# M4 reconciliation and M5 recovery plan — November 29, 2026

## Reconciled status

The November 28 baseline closed without a Leo walkthrough, D-004–006, separate P3/P4/P5
dispositions, residual-risk acceptance or an explicit M4 response. M4 is therefore
**missed/pending**. The baseline date is unchanged and the sponsor decision remains pending.

This is a program validation and authority gap, not a failed candidate. Exact retained candidate
`b6b6878a3c4fdc700683508a19b5a5bc2e178671` remains ready for review with its v4 nomination and
archive unchanged. PR #1 remains draft, open and unmerged. No tag, release, deployment, v5
nomination or M5 authority is created by this record.

M5 remains December 12, pending and at risk.

## Recovery sequence

1. Run the existing 20–30 minute assisted P3/P4/P5/M4 review at the earliest opportunity.
   Record observations actually performed on their real date, and explicitly mark any
   desktop/device or screen-reader check not run.
2. Record D-004–006, each P3/P4/P5 disposition, residual-risk choices and the explicit M4
   decision separately. Do not infer acceptance from silence or green CI.
3. Correct only critical findings that block the declared workflow or release controls. Keep
   feature scope frozen through M5.
4. If candidate code changes, repeat rehearsal, hosted matrices, retained archive publication
   and a separate superseding nomination. Documentation-only program records do not nominate a
   new candidate.
5. If M4 is explicitly approved or approved with conditions, perform the final acceptance
   scenarios against the then-current exact candidate and retain the M5 evidence. Merge, tag,
   release and deployment remain separately authorized actions.

## November 29 stabilization boundary

Hosted CI now requests exact wheel-build tools: `packaging==26.4`, `setuptools==84.2.1` and
`wheel==0.48.0`. This reduces resolver drift and makes the build backend used by the clean-wheel
check explicit while preserving the package's public `setuptools>=77` compatibility floor.

These network-fetched pins do **not** provide hashes, signatures, attestations, index or artifact
authenticity, a hermetic runner/Python/pip environment, or an SBOM. They do not alter runtime
dependencies, product behavior, the retained v4 evidence or any release authority. Push run
46252471070 and PR run 46252474850 passed the full Python 3.11/3.12 and Chromium matrices; the
Python 3.11 log confirms all three selected versions were installed before verification.

## Control point

Reassess immediately after the assisted review. If sponsor availability remains the constraint,
keep M4 missed/pending and report M5 red when the remaining acceptance window can no longer
absorb the walkthrough, any critical correction and final evidence run. Do not move either
baseline silently.
