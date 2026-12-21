# Leo's phase approval guide

Requested by Leo on September 14, 2026. All approval records start pending.
This guide adds review instructions; it does not approve the existing concept,
close any phase, or change the [delivery dates](ROADMAP.md).

## Current disposition — September 22, 2026

Leo explicitly delegated time-critical phase decisions. The [delegated decision record](reviews/2026-09-22-delegated-decisions.md) is authoritative over historical pending statements below: **P0/D-001–003 approved; P1 and P2 approved with conditions for continued development**. The delegation period has ended, but those recorded decisions remain effective and are not reopened. Personal walkthroughs remain unperformed; future gates still require evidence. Final product acceptance remains separate.

Current engineering input, December 21: v5 nominates exact commit `be1012e…163c49` for M4
engineering review only. It preserves v1-v4 and does not record sponsor observation or grant
P3/P4/P5, D-004–006, M4, M5, merge, tag, release, deployment, certification or acceptance
authority. Use the two-root session control and record actual observations before disposition.

## Your responsibility

**Verification:** review evidence that the implementation meets its documented requirements.
**Validation:** try or observe the intended engineering task and judge whether it solves the user's problem.

The development/QA team supplies tests, fixtures, results, defects and a recommendation.
You review the evidence, perform or observe the walkthrough, challenge unclear behavior,
and record your decision. You do not need to read every line of code or rerun the whole suite.
Allow 20–30 minutes per phase; allow 45–60 minutes for operator/release acceptance.
Watching an assisted demonstration is allowed: record it as observed, not personally executed.
An iPhone can be used for document review; command-line exercises need a prepared computer
or an assisted demonstration. Dashboard device support will be declared in its review packet.

## Required packet before every approval request

- [ ] Phase, gate, target date and exact candidate commit/version identified.
- [ ] Changes and user benefit explained in plain language.
- [ ] Requirement IDs linked to actual tests, outcomes and evidence files.
- [ ] Setup prerequisites, exact commands or clicks, supplied input files and expected output included.
- [ ] Passing, failing and invalid/missing-input cases included where applicable.
- [ ] Known defects, limitations, schedule impact and recommendation stated.
- [ ] Checklist below copied into a dated review record, with space for actual observations.

Future exercises below are acceptance scenarios, not commands for shipped features.
Before presenting a future phase for approval, the team must supply runnable,
candidate-specific instructions and reference results. Missing evidence means not ready.

## P0 — Concept and scope / M0, September 19

Read [the concept review](reviews/2026-09-14.md) and [roadmap](ROADMAP.md).

- [ ] Verification: find the intended user, three use cases, exclusions, deliverables and dates;
      flag any requirement whose success cannot be demonstrated.
- [ ] Validation: walk through importing communications data, investigating a failed requirement,
      and handing off evidence. Explain whether this is the product you want built.
- [ ] Decide D-001: retain communications-link verification or describe the replacement.
- [ ] Decide D-002: retain the listed prototype exclusions or specify changes and priorities.
- [ ] Decide D-003: prioritize failed-link investigation, then malformed-input and passing controls.

Expected: an agreed problem, scope and demonstrable success criteria.
Approve the concept only; this does not accept working software.
Decision: **Approved by delegation September 22**. Leo's personal walkthrough remains
unperformed; see the authoritative current disposition above.

## P1 — Core execution / M1, October 3

Review [the CLI and evidence instructions](MANUAL.md) and candidate-specific CI evidence.
Use the [September 15 P1 candidate packet](reviews/2026-09-15-p1.md) for the consolidated
evidence map, executable controls and actual decision record.

- [ ] Verification: inspect both supported Python CI jobs and clean-install results for the
      candidate. Confirm graph validation, failure propagation, evidence and CLI criteria have proof.
- [ ] Run or observe the current synthetic workflow using the manual. Predict results first:
      health/ingest succeeded, link-check failed, report blocked, exit 1, evidence preserved.
- [ ] Reopen the record using the manual's evidence API. Confirm the same run ID and results,
      without executing another test.
- [ ] Observe the supplied invalid-dependency and existing-output cases. Expected: invalid
      workflow exits 2 without run evidence; an existing evidence file is not overwritten.
- [ ] For final P1 closure, review the completed requirement-verdict/error model demonstration:
      a valid failing measurement differs from an execution error and a blocked check.
      This model and its separate versioned binding artifact are now implemented; use the
      candidate packet for exact evidence and commit references.
- [ ] Validation: explain which steps ran, why the report was blocked, and what evidence you
      would hand another engineer. Ask for clearer feedback if the output is ambiguous.

Expected: all P1 exit criteria evidenced and the core behavior understandable.
Additional implemented exercise: run or observe `python -m examples.verdict_demo`.
Verify COM-LINK-001 is fail while link-check/handoff executed successfully; INVALID
is error and BLOCKED/MISSING are not_evaluated. Explain why a failed requirement is
not a crashed check. Assessment recomputed from saved/reopened evidence must be
identical using the same serialized bindings and confirm the assessment's binding digest
matches that artifact. This API-only
exercise does not change the CLI's execution exit codes or establish full provenance.
The synthetic demo alone is insufficient for full P1 acceptance.
Decision: **Approved with conditions for continued development September 22**. Leo's
personal walkthrough and final product acceptance remain unperformed.

## P2 — Durable storage / M2, October 17 (planned)

Candidate packet: [September 22 P2 verification/validation walkthrough](reviews/2026-09-22-p2.md).
Run `python -m examples.p2_approval_demo` for the four combined controls.

- [ ] Verification: review restart, incomplete-write and duplicate-execution test evidence.
- [ ] Follow the supplied interruption exercise; record the run ID and completed steps,
      stop at the specified safe test point, restart and reopen the record.
- [ ] Compare before/after evidence. Expected: committed results survive; incomplete work is
      identified; completed work is not silently duplicated. Resume behavior matches the documented policy.
- [ ] Validation: explain how you would recover from an interrupted session and distinguish a
      completed record from one needing attention.

Approval covers persistence/recovery, not hardware side-effect guarantees.
Decision: **Approved with conditions for continued development September 22**. Leo's
personal walkthrough and final product acceptance remain unperformed.

## P3 — Engineering data and faults / M2 slice October 17; complete by M3 November 7 (planned)

Exact-candidate packet: [October 24 P3/P4/P5 operator acceptance](reviews/2026-10-24-p345-operator-acceptance.md).

- [ ] Verification: inspect the schema, declared units, reference calculations and fault fixtures.
- [ ] Load the supplied passing and failing CSVs using the packet's steps. Compare a selected
      sample with its independently calculated expected value and threshold.
- [ ] Load missing-column, invalid-unit and malformed-value cases. Expected: explicit input
      errors and unavailable dependent checks; invalid evidence must never produce a pass.
- [ ] Apply the supplied deterministic fault twice with the same configuration.
      Expected: the same engineering outcome; run IDs/timestamps may differ.
- [ ] Validation: decide whether importing and diagnosing these files resembles your intended
      test workflow and whether the error tells you what to correct.

Synthetic fixtures establish software behavior. Measured-data validation remains separately
pending until a suitable authorized dataset is tested.
Decision: **Pending**. Actual observations/conditions: **Not yet recorded**.

## P4 — Requirements and reports / M3, November 7 (planned)

Use the same [October 24 exact-candidate packet](reviews/2026-10-24-p345-operator-acceptance.md)
and record P4 separately from P3/P5.

- [ ] Verification: select one failing requirement; trace its ID to input identity, procedure/
      configuration version, threshold, calculation, failing samples and final verdict.
- [ ] Export JSON and HTML, reopen the run, and compare the engineering results across views.
      Expected: matching verdicts and traceable evidence, with no need to rerun measurements.
- [ ] Inspect a missing-evidence example. Expected: an explicit unavailable/error state,
      with no unsupported pass or invented measurement.
- [ ] Validation: use the report to explain the failure and next investigation step without
      asking the developer to reconstruct it.

Expected: a report another engineer can understand and audit.
Decision: **Pending**. Actual observations/conditions: **Not yet recorded**.

## P5 — Operator dashboard / M3, November 7 (planned)

Use the same [October 24 exact-candidate packet](reviews/2026-10-24-p345-operator-acceptance.md)
and the [October 26 weekly trust-boundary review](reviews/2026-10-26.md). Leave manual-device,
screen-reader/WCAG and human observations pending until performed.

- [ ] Verification: review API, dashboard, accessibility and end-to-end test evidence against
      the declared supported environment.
- [ ] Use the packet command to prepare the exact-candidate runs, then launch the read-only
      dashboard. Inspect the failed requirement and samples, return to the investigation
      view, download the handoff and reopen it with the supplied CLI command.
- [ ] Inspect the prepared PASS, natural-FAIL and synthetic-FAIL runs plus the retained
      malformed-input refusals. Expected: dashboard, stored evidence and reports agree;
      invalid input creates no run and is recorded only in preparation evidence.
- [ ] Validation: attempt the journey using the operator guide. Record where you need help,
      confusing labels, missing information and steps that do not support your task.
      Assisted steps remain marked assisted and unresolved usability issues get defect IDs.

Expected: the intended user can complete the agreed journey; any critical usability blocker
is resolved before phase acceptance.
Decision: **Pending**. Actual observations/conditions: **Not yet recorded**.

## P6 — AI assistance / optional, no committed delivery date (planned)

- [ ] Verification: review the evaluation set, baseline comparison and permission boundaries.
- [ ] Compare a suggestion with its cited run evidence; try missing evidence and a misleading
      input from the supplied evaluation set.
- [ ] Expected: AI cannot alter deterministic verdicts or invent supporting measurements;
      unsupported claims are identified and evaluated.
- [ ] Validation: decide whether the assistance provides useful explanation beyond the
      deterministic report and whether its limitations are acceptable.

Record approve/change/defer. Deferring P6 does not block the December prototype.
Decision: **Pending**. Actual observations/conditions: **Not yet recorded**.

## P7 — Release / M4 November 28 and M5 December 12 (planned)

**Current status (December 12): both baselines were reached; M4 and M5 dispositions remain
missed/pending.** The heading retains the exact reviewed guide contract used by the immutable
candidate-readiness evidence; current status is recorded separately rather than rewriting that
candidate-bound control input.

### M4: permission to enter final acceptance testing

- [ ] Verification: review requirement coverage, integrated regression, clean-install proof,
      performance results against documented targets, the
      [candidate-bound threat model](THREAT_MODEL.md), the
      [release-readiness inventory](release-readiness-v1.json) and open defects. The inventory
      supplies an exact-candidate coverage/defect/guide checklist; it is an input to this
      review, not evidence that the review occurred. A complete machine model is not security
      acceptance; review its residual risks and confirm the candidate still matches the
      trusted-local/no-sensitive-data boundary.
- [ ] Build or receive the exact-candidate packet using the
      [manual procedure](MANUAL.md#p7-m4-release-candidate-evidence-packet), run its portable
      inspector, and review the enclosed blank `M4-ACCEPTANCE-SCRIPT.md`. Confirm the packet
      reports PACKET-001–006, preserves any release blockers and still marks M4, M5 and human
      acceptance pending. `packet_complete_for_m4_review` means ready to review, not approved.
- [ ] Follow or observe installation in the declared clean environment using only the guide.
      Expected: the candidate starts and the documented demonstration works.
- [ ] Validation: confirm the final acceptance script covers your intended workflow and that
      limitations and remaining noncritical issues are explicit.

M4 acceptance permits final testing; it does not constitute M5 product acceptance.
M4 sponsor decision: **Pending**. M4 baseline status: **Missed/pending after the November 28
baseline closed without the required validation or explicit decision**. Actual
observations/conditions: **Not yet recorded**. Engineering evidence is ready for review, but the
required sponsor validation and explicit response were absent; see the
[gate disposition](reviews/2026-11-28-m4-gate-disposition.md) and
[recovery plan](reviews/2026-11-29-m5-recovery-plan.md). This is not candidate rejection or
inferred approval.

### M5: prototype acceptance

Use the tested [M5 acceptance session](reviews/2026-12-09-m5-acceptance-session.md) from two
distinct clean roots: a current program-control checkout containing the validator and a detached
exact-candidate checkout. Exact candidate selection plus complete review context permits only the
pre-M4 observation stage. Record actual observations and prerequisite dispositions before M4;
coherent M4 approval then permits M5 scenarios and final disposition. Run
`python -m examples.m5_decision_record preflight` between stages. After any scenario is performed,
retain its relative-path evidence beneath one private outside-checkout root, run
`verify-evidence`, and supply that root to preflight with `--evidence-root`. The controls reject
inconsistent records, dirty/substituted roots, control-tool disappearance, unsafe evidence paths
and byte/digest disagreement; they do not authenticate reviewer/producer/time, validate scenario
meaning or grant authority.

- [ ] Repeat the passing, failing, malformed-input, recovery and report-handoff scenarios
      against the exact release candidate and retain the results.
- [ ] Verify fixes and confirm there are no unresolved critical acceptance failures.
- [ ] Validation: judge whether the whole workflow meets the agreed user need and whether
      another engineer can reproduce it using the operator/developer manuals.
- [ ] Record the accepted version, evidence bundle and any explicitly accepted limitations.
      If release tagging follows this decision, link the tag to the accepted commit.

M5 decision: **Pending**. Actual observations/conditions: **Not yet recorded**.

## How to record your decision

Reply here in ChatGPT or in the relevant GitHub review. A concise response is sufficient:
"P1 — request changes. I observed the demo; reopening evidence was unclear. Please
add the missing instruction and demonstrate it again."

For each phase, copy this record into its dated review packet:

- Phase/gate and candidate commit:
- Evidence/CI/fixture links:
- Reviewer: Leo (record the actual reviewer)
- Method: personally executed / observed demonstration / document review
- Checklist results: item, expected result, actual result, pass/fail/not run
- Verification conclusion:
- Validation conclusion:
- Decision: pending / approve / approve with conditions / request changes / defer
- Conditions or defects, owner and due date:
- Exact decision IDs covered by each owned action:
- Actual response (verbatim) and response date/time:
- Recheck evidence and condition closure, if applicable:

Full acceptance requires the phase criteria, evidence and Leo's actual approval.
Conditional approval remains conditional until its conditions are evidenced and
disposed of as specified by Leo; it is not automatically full gate closure.
Critical acceptance failures require correction or an explicit scope/baseline change.
A scope change must never relabel a failing test as passing.
No response means pending. Routine reversible authorized development may continue.
Product acceptance is separate from a GitHub merge or deployment decision.
