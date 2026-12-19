# M5 acceptance session — December 9, 2026

## Purpose, roots and activation gate

This 45–60 minute staged session is an execution plan, not evidence that M5 occurred. It uses
two separate clean Git top levels because the retained v4 candidate predates the program-head
decision validator:

- `CONTROL_ROOT`: a clean current program-head checkout containing this runbook and
  `examples.m5_decision_record`; never switch it to the candidate.
- `CANDIDATE_ROOT`: a distinct clean detached checkout of the exact selected candidate; run
  candidate tests, preparation and product scenarios only here.
- `DECISION_RECORD`: a private file outside both roots. Keep scenario evidence outside both
  roots as well.

The retained v4 option is exact commit `b6b6878a3c4fdc700683508a19b5a5bc2e178671`.
A superseding candidate requires its own rehearsal, hosted matrices, retained archive, nomination
and regenerated inputs. The [December 8 executive brief](2026-12-08-m5-executive-decision-brief.md)
is the candidate-choice surface; the [approval guide](../APPROVALS.md) governs authority.

Candidate selection plus complete review context activates only the pre-M4 observation stage.
M4 remains pending until the observations and D-004–006/P3/P4/P5/risk dispositions are actually
recorded. A coherent M4 approval then activates M5 scenarios and disposition. This plan cannot
select a candidate, perform an observation, decide M4/M5, accept risk, authenticate a person or
time, merge, tag, release, deploy or close integration-held issues.

## 0–10 minutes — establish distinct clean roots and select a candidate

Set absolute paths appropriate for the trusted workstation. The Git roots must be distinct;
the decision record and evidence root must stay outside both:

```bash
CONTROL_ROOT=/absolute/path/to/chimera-program-control
CANDIDATE_ROOT=/absolute/path/to/chimera-retained-v4
DECISION_RECORD=/absolute/path/to/private/chimera-m5-decision.json
EVIDENCE_ROOT=/absolute/path/to/private/chimera-m5-evidence
```

Create the detached candidate worktree without changing the control checkout:

```bash
git -C "$CONTROL_ROOT" status --short
git -C "$CONTROL_ROOT" worktree add --detach "$CANDIDATE_ROOT" b6b6878a3c4fdc700683508a19b5a5bc2e178671
(cd "$CONTROL_ROOT" && python -m examples.m5_decision_record prepare "$DECISION_RECORD")
```

Record the actual participant, offset-bearing time, method, environment, verbatim response and
exact candidate identity. Leave observations and decisions pending. Then run from the control
root:

```bash
(cd "$CONTROL_ROOT" && python -m examples.m5_decision_record inspect "$DECISION_RECORD")
(cd "$CONTROL_ROOT" && python -m examples.m5_decision_record preflight "$DECISION_RECORD" --control-root "$CONTROL_ROOT" --candidate-root "$CANDIDATE_ROOT")
```

Expected preflight: both clean full SHAs, `session-stage: observation_ready`, and exit 0. The
preflight rejects identical or symbolic roots, non-top-level or dirty checkouts, a candidate HEAD
different from the record, a changed/missing control validator, a record inside either checkout,
and state/root changes during inspection. It proves local coherence only—not authority.

## 10–25 minutes — verify the candidate and perform pre-M4 observations

Run candidate controls only from the candidate root:

```bash
(cd "$CANDIDATE_ROOT" && python -m unittest discover -s tests -q)
(cd "$CANDIDATE_ROOT" && scripts/verify_clean_install.sh)
(cd "$CANDIDATE_ROOT" && python -m examples.operator_acceptance_prep --candidate-commit b6b6878a3c4fdc700683508a19b5a5bc2e178671 --output /absolute/path/to/private/chimera-m5-acceptance)
(cd "$CANDIDATE_ROOT" && python -m chimera.cli serve-dashboard /absolute/path/to/private/chimera-m5-acceptance/runs --port 8765)
```

Follow `operator-observations.md` and the [manual journey](../MANUAL.md#p3p4p5-operator-acceptance-preparation).
Record operator, same-device manual and compatible screen-reader observations only when actually
performed. Automated Chromium or narrow viewport output cannot fill a human observation field.
Stop the loopback server with Ctrl+C. A dirty/different checkout or failed control stops the
session.

## 25–35 minutes — disposition prerequisites and M4

Record D-004–006, P3/P4/P5, residual risk and M4 based on the actual observations. A conditional
decision requires one or more owned actions whose exact `decision_ids` explicitly cover that
decision. One unrelated action cannot satisfy multiple unstated conditions. Critical blockers
require `request_changes`; they cannot be relabeled as conditions to meet the date.

Run the control-root checks again:

```bash
(cd "$CONTROL_ROOT" && python -m examples.m5_decision_record inspect "$DECISION_RECORD")
(cd "$CONTROL_ROOT" && python -m examples.m5_decision_record preflight "$DECISION_RECORD" --control-root "$CONTROL_ROOT" --candidate-root "$CANDIDATE_ROOT")
```

An M4 result other than `approve` or `approve_with_conditions` stops M5 execution. A coherent M4
approval produces `session-stage: m5_scenario_ready` until every final scenario passes.

## 35–50 minutes — execute and bind required M5 scenarios

Use the candidate workspace and retain one evidence file or bundle per record ID outside both
source roots:

| Record ID | Required result |
|---|---|
| `clean_install` | Candidate installs and its installed API/CLI journey completes. |
| `passing_workflow` | PASS evidence, binding and report agree. |
| `natural_failure` | Below-threshold data remains a valid natural FAIL. |
| `synthetic_failure` | Fault provenance remains visible and FAIL is not relabeled. |
| `malformed_input` | Invalid input is refused without a completed run. |
| `recovery_reopen` | Completed recovery is idempotent and conflicting input fails closed. |
| `report_agreement` | JSON, HTML, evidence and binding identify the same verdict. |
| `handoff_reinspection` | Exported handoff independently reinspects with the same identity. |
| `operator_dashboard` | Read-only dashboard navigation and evidence links work as observed. |

For every performed scenario, store a bounded regular evidence file beneath `EVIDENCE_ROOT` and
record its unique normalized relative POSIX reference plus SHA-256. `passed` means the documented
expected behavior occurred, including controlled FAIL behavior; `failed` means it did not.
`not_performed` cannot carry evidence. Verify the actual referenced bytes from `CONTROL_ROOT`:

```bash
(cd "$CONTROL_ROOT" && python -m examples.m5_decision_record verify-evidence \
  "$DECISION_RECORD" --evidence-root "$EVIDENCE_ROOT")
(cd "$CONTROL_ROOT" && python -m examples.m5_decision_record preflight \
  "$DECISION_RECORD" --control-root "$CONTROL_ROOT" \
  --candidate-root "$CANDIDATE_ROOT" --evidence-root "$EVIDENCE_ROOT")
```

The verifier rejects escape, ambiguous or duplicate references, symbolic path components,
non-regular/missing/changed/oversized files and digest mismatch. It proves local byte agreement
at inspection only—not producer identity, trusted time, scenario semantics or source measurement.

Run `inspect` and the evidence-gated `preflight` again from `CONTROL_ROOT`. Passing all scenarios
with M4 approved produces `session-stage: m5_disposition_ready`. A failed scenario produces
`blocked_by_scenario`; do not record acceptance.

## 50–60 minutes — final disposition and preservation

Record Leo's actual response verbatim and choose one allowed M5 result: `accept`,
`accept_with_conditions`, `request_changes` or `defer`. Bind every conditional decision to its
owned actions, run the inspector and preflight once more, and preserve the record plus printed
semantic SHA-256 with the actual evidence. Do not commit sensitive personal data.

The final preflight must again include `--evidence-root "$EVIDENCE_ROOT"`. Its stage is
`disposition_recorded`; it does not mean accepted. The semantic digest binds canonical record
meaning and the evidence verifier separately checks referenced local content. Neither proves
reviewer/producer identity, clock, scenario meaning, source measurement or legal authority. A
valid record creates no tag, release or deployment.

## Current unperformed state

As of December 12, candidate choice, reviewer/method/time, all human observations, every
scenario, D-004–006, P3/P4/P5, residual risk, M4 and M5 remain pending or not performed. M4 is
missed/pending; M5 reached its December 12 baseline without sponsor disposition and is also
missed/pending.
