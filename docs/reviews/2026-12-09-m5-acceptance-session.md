# M5 acceptance session — December 9, 2026

## Purpose and activation gate

This 45–60 minute session is an execution plan, not evidence that M5 occurred. Do not start it
until Leo has selected an exact candidate and M4 is recorded as `approve` or
`approve_with_conditions` in a valid [M5 decision record](../m5-decision-record-v1.json).
The retained v4 option is exact commit `b6b6878a3c4fdc700683508a19b5a5bc2e178671`; later program
heads are not silently eligible. A superseding candidate requires its own rehearsal, hosted
matrices, retained archive, nomination and regenerated session inputs.

The [December 8 executive brief](2026-12-08-m5-executive-decision-brief.md) remains the candidate
choice surface. The [approval guide](../APPROVALS.md) governs authority. This session cannot
select a candidate, approve M4/M5, accept residual risk, authenticate a person or time, merge,
tag, release, deploy or close integration-held issues.

## 0–5 minutes — open and validate the authority record

Create a new private pending record outside the repository. The command refuses overwrite and
symbolic-link output:

```bash
python -m examples.m5_decision_record prepare /tmp/chimera-m5-decision.json
```

Record the actual participant, offset-bearing observation time, method, environment, verbatim
response, candidate choice/identity, D-004–006, P3/P4/P5, residual-risk disposition and M4
decision. Do not copy a synthetic test value. Before continuing, require:

```bash
python -m examples.m5_decision_record inspect /tmp/chimera-m5-decision.json
```

Expected: exit 0, the exact selected candidate, a canonical semantic SHA-256 and no M5
acceptance. Inspection proves internal coherence only—not authorship, trusted time or authority.
An M4 decision other than `approve` or `approve_with_conditions` stops this session.

## 5–15 minutes — establish the exact clean environment

Use a new trusted local checkout with no sensitive data. For retained v4:

```bash
git switch --detach b6b6878a3c4fdc700683508a19b5a5bc2e178671
python -m unittest discover -s tests -q
scripts/verify_clean_install.sh
```

Record the OS, Python/browser versions, command results and retained paths. A dirty or different
checkout, failed regression, or failed clean install stops the session. These checks use the
candidate's own tree; later program-head controls do not retroactively become v4 evidence.

## 15–35 minutes — execute the required product scenarios

Build the candidate-bound operator workspace outside the checkout:

```bash
python -m examples.operator_acceptance_prep \
  --candidate-commit b6b6878a3c4fdc700683508a19b5a5bc2e178671 \
  --output /tmp/chimera-m5-acceptance

python -m chimera.cli serve-dashboard \
  /tmp/chimera-m5-acceptance/runs --port 8765
```

Follow `operator-observations.md` and the [manual's acceptance journey](../MANUAL.md#p3p4p5-operator-acceptance-preparation).
Retain evidence for each required record ID exactly once:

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

Stop the loopback server with Ctrl+C. Record operator, same-device manual and compatible
screen-reader observations only when actually performed. Automated Chromium or a narrow viewport
does not fill a human observation field.

## 35–50 minutes — bind retained evidence

For every performed scenario, store a repository-independent evidence reference and the SHA-256
of the retained file or bundle in `/tmp/chimera-m5-decision.json`. `passed` means the scenario's
documented expected behavior occurred—including controlled FAIL behavior where specified.
`failed` means it did not. `not_performed` cannot carry evidence.

Record owned actions and dates for every conditional decision. Critical blockers require
`request_changes`; they cannot be converted into a conditions label merely to meet the date.
Then run:

```bash
python -m examples.m5_decision_record inspect /tmp/chimera-m5-decision.json
```

The validator rejects M5 acceptance unless the exact candidate is selected, M4 and D-004–006 and
P3/P4/P5 are approved or approved with conditions, residual risk is explicitly accepted, every
human observation occurred, every scenario passed, the human response is populated, and every
conditional decision has an owned action.

## 50–60 minutes — disposition and preserve

Record Leo's response verbatim and choose one allowed M5 result: `accept`,
`accept_with_conditions`, `request_changes` or `defer`. Run the inspector again and preserve the
record plus its printed semantic SHA-256 with the actual review evidence. Do not commit a record
containing sensitive personal data.

The digest binds canonical record meaning, not the reviewer, clock, source measurement or legal
authority. A valid record does not itself create a tag, release or deployment. Those actions
remain separate and require the accepted exact commit and explicit authorization.

## Current unperformed state

As of December 9, candidate choice, reviewer/method/time, all human observations, every scenario,
D-004–006, P3/P4/P5, residual risk, M4 and M5 remain pending or not performed. M4 remains
missed/pending and M5 December 12 is three days away and at risk.
