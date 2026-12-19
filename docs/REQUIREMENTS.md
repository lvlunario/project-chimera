# Foundation requirement traceability

Current acceptance: P0 approved by delegation; P1/P2 conditionally accepted for progression
September 22 under [the decision record](reviews/2026-09-22-delegated-decisions.md).
Historical pending statements below describe their original slices, not today's decisions.
Personal walkthroughs and final acceptance remain unperformed/open.

## Communications-link prototype requirement v1

The prototype's primary domain requirement is explicit rather than inferred from its use in
bindings, reports and demonstrations.

| ID | Requirement | Evidence |
|---|---|---|
| COM-LINK-001 | For a valid communications dataset and configured threshold, pass only when every link-margin sample is greater than or equal to the threshold; otherwise fail and preserve the below-threshold samples, exact threshold, source identity and any synthetic-fault provenance for investigation | telemetry threshold tests; integrated operator pass/fail controls; reopened JSON/HTML report agreement |

Malformed, unavailable or inconsistent evidence is an error or `not_evaluated`, never a
COM-LINK-001 pass. Synthetic results remain explicitly labeled and do not establish physical
radio performance.

## M4 engineering candidate nomination v1

This P7 control freezes one exact engineering candidate after the existing rehearsal and
hosted push/PR-integration evidence have been inspected. It is a durable nomination input,
not M4 permission, a GitHub attestation or a human decision.

| ID | Requirement | Evidence |
|---|---|---|
| NOMINATE-001 | Reinspect one published rehearsal, derive its exact candidate and receipt/packet identities, and refuse any blocker, mismatch or incomplete packet | `examples/release_candidate_nomination.py`; rehearsal-binding and blocked-input tests |
| NOMINATE-002 | Admit only canonical caller-supplied connected-GitHub evidence containing one successful push run and one successful PR-integration run for the same source candidate, each with successful Python 3.11, Python 3.12 and Chromium jobs | hosted-run schema, job-inventory, conclusion, URL and commit negative tests |
| NOMINATE-003 | Preserve the readiness record's dated defect snapshot and recompute its exact nonnegative age at nomination without creating a freshness threshold or trusted-time claim | snapshot chronology, type and tamper tests |
| NOMINATE-004 | Publish canonical UTF-8 JSON only to a new regular outside-checkout/outside-rehearsal path; provide bounded portable inspection that rechecks the linked rehearsal without writing | publication, no-overwrite, symlink, canonical-reopen and read-only inspection tests |
| NOMINATE-005 | State only `nominated_for_m4_review`, keep P3/P4/P5, M4/M5 and human acceptance pending, and require a later explicit nomination record to supersede the exact SHA | authority-tamper, phase-disposition and CLI wording tests |
| NOMINATE-006 | Retain a candidate-qualified deterministic rehearsal archive for each archived nominee and regression-pin its byte identity, portable inspection result, candidate, receipt/packet identities and pending-authority state against the separately retained nomination | `docs/evidence/chimera-m4-review-9edce78.zip`; `docs/evidence/chimera-m4-review-b6b6878.zip`; retained v3/v4 archive/nomination regression |
| NOMINATE-007 | Portably reinspect a canonical nomination directly against its deterministic rehearsal archive without the source directory; reuse bounded archive validation, fail closed on candidate/rehearsal/defect/chronology divergence and retain every human/gate authority as pending | `examples/release_candidate_nomination.py inspect-archive`; archive-only positive, divergence, malformed-archive and optimized-mode regressions |
| NOMINATE-008 | Supersede a retained candidate only through a separately named nomination/archive pair; bind the exact tested candidate to connected push/PR evidence and its dated complete defect snapshot, regression-pin both new byte identities, and leave every prior record immutable | `docs/m4-candidate-nomination-v4.json`; `docs/evidence/chimera-m4-review-b6b6878.zip`; retained v1-v4 identity and archive regressions |
| NOMINATE-009 | Reinspect every retained nomination/archive pair in chronological order through one read-only command; require the v3 origin, consecutive versions and the explicit v4/current-candidate tail; reject missing endpoints, duplicate candidates or non-increasing nomination times; and identify the last validated pair as the current engineering nominee without granting phase, gate or human authority | `examples.release_candidate_nomination.py inspect-retained`; retained-lineage success, missing endpoint, skipped version, duplicate, chronology and failed-closed CLI regressions |

The connected GitHub evidence document is an offline inspection snapshot supplied by the
operator. The command validates and content-binds it but does not call GitHub, prove that the
snapshot is authentic or make green automation equivalent to acceptance. A nomination must
be superseded rather than edited when the candidate changes. Retaining one vetted synthetic
archive is a bounded program evidence decision, not a general artifact service, signature or
acceptance decision.

## Exact-candidate review rehearsal v1

This P7 convenience control composes the existing acceptance and release controls into one
local review directory. It reduces setup drift; it does not create new engineering authority
or perform Leo's walkthrough.

| ID | Requirement | Evidence |
|---|---|---|
| REHEARSAL-001 | Require a full clean candidate commit, a new output outside the checkout and private staging; publish only after a final clean-candidate check, with an incomplete-publication marker on failure | `examples/release_review_rehearsal.py`; candidate/output/publication tests |
| REHEARSAL-002 | Generate the operator workspace, performance record, threat assessment, readiness inventory and M4 packet for one candidate and one canonical UTC timestamp; self-inspect the packet before publication | integrated rehearsal regression; packet inspection equality |
| REHEARSAL-003 | Publish a canonical receipt with sorted relative byte/SHA-256 identities for every regular output except the receipt, plus explicit component, packet and blocker status; expose read-only CLI reinspection that does not consult Git or change the published directory | receipt reopen/tree-identity and portable CLI reinspection tests |
| REHEARSAL-004 | Retain blocked release-control status and keep P3/P4/P5, M4/M5 and human acceptance pending; never upload, merge, tag, release or deploy | blocked CLI regression, fixed scope and pending-decision assertions |
| REHEARSAL-005 | Export one already validated rehearsal as a byte-repeatable bounded stored ZIP containing exactly its canonical receipt and indexed artifacts; portably reinspect it without Git, reject unsafe/tampered archive structure, and retain the same complete/blocked and pending-authority state | `examples/release_review_archive.py`; deterministic round-trip, attack-surface, output-boundary and optimized-mode tests |
| REHEARSAL-006 | After complete outer-archive and embedded-packet validation, optionally materialize only the embedded M4 packet through its existing safe extractor into a new outside-checkout directory; refuse overwrite, symbolic-link and malformed-input paths while preserving complete/blocked and pending-authority state | `examples.release_review_archive.py --extract-packet-to`; retained-binder, no-overwrite, invalid-outer, blocked-state and optimized-mode tests |

`packet_complete_for_m4_review` still means only that the existing packet contract is
internally complete. The rehearsal command is a setup shortcut, not a new gate result.

## M4 release-candidate evidence packet v1

This P7 control packages the already generated operator, performance, threat-model and
release-readiness records with their exact candidate review documents and an intentionally
blank M4 acceptance script. The packet is a portable review input, never a release,
phase decision, CI result or substitute for Leo's observations.

| ID | Requirement | Evidence |
|---|---|---|
| PACKET-001 | Assemble only from a full clean candidate checked before assembly and publication; require every canonical source record to identify that candidate, use the fixed scope/limitations and predate the packet | `examples/release_candidate_packet.py`; candidate, chronology and scope negative tests |
| PACKET-002 | Include the complete operator-acceptance workspace and independently recheck PASS, natural FAIL, synthetic FAIL, malformed refusal, unavailable evidence, unchanged resume, identical handoffs, dashboard export agreement and still-unperformed human observations | operator record/workspace cross-field and mutation tests |
| PACKET-003 | Derive fixed performance outcomes, threat-model summaries and release-readiness requirement/defect/guide inventories from their underlying candidate evidence; retain coherent release-control failures as explicit packet blockers | performance/threat/readiness adversarial regressions and blocked-packet test |
| PACKET-004 | Include exact candidate review guides and machine manifests; verify their byte/SHA-256 identities and ordered requirement/heading coverage without treating identity as authenticity | bundled candidate-file, manifest and guide validation tests |
| PACKET-005 | Emit a bounded fixed-metadata stored ZIP whose manifest indexes the exact version-1 member allowlist; reject duplicate, traversing, encrypted, compressed, unindexed, unexpected or file/path-prefix-colliding members and extract only into a new outside-checkout directory | repeat-byte, archive-tamper, prefix-collision and no-overwrite extraction tests |
| PACKET-006 | Generate a blank candidate-bound M4 script and keep M4, M5, P3/P4/P5 disposition and human acceptance pending; never tag, merge, publish or deploy | acceptance-script content checks, fixed packet scope and pending-decision assertions |

`packet_complete_for_m4_review` means only that the fixed packet contract is internally
complete. `blocked_by_release_controls` preserves a reviewable packet while preventing a
false ready claim. SHA-256 and Git identities detect disagreement; they are not signatures,
trusted timestamps, execution attestation or human approval.

## Release-readiness review inputs v1

This P7 control assembles an exact-candidate inventory for M4 review. It covers the
requirements declared in this document, the dated open-defect snapshot and required guide
headings. A complete machine record is not a release declaration, test-result substitute,
phase closure or human acceptance.

| ID | Requirement | Evidence |
|---|---|---|
| READINESS-001 | Cover every requirement identifier declared as a table row in this document exactly once, and reject missing, duplicate or undeclared coverage | `docs/release-readiness-v1.json`; inventory mismatch tests |
| READINESS-002 | Preserve a dated snapshot of every open GitHub issue titled `Defect:`, including severity, engineering disposition, candidate evidence and explicit release-blocker state; report its exact nonnegative age at assessment | connected GitHub open-issue listing filtered by title prefix; defect consistency, assessment-age and blocker tests |
| READINESS-003 | Verify exact required headings, in document order, across the README, manual, approval guide, quality plan, threat model and current operator-acceptance packet | guide identity/heading tests |
| READINESS-004 | Bind a canonical assessment to the full clean candidate, manifest digest and exact byte/SHA-256 identities of every referenced regular tracked file; refuse unsafe output | `examples/release_readiness.py`; candidate/path/publication negative tests |
| READINESS-005 | Keep P3/P4/P5 observations, D-004–006, M4/M5 decisions and human acceptance explicitly pending; never translate a complete inventory into approval | manifest release-review fields, assessment wording and CLI regression |

`review_inputs_complete` means that the fixed offline inventory is internally complete for
the named candidate. Assessment schema v2 exposes the defect snapshot's exact age in seconds
at assessment generation and the packet independently recomputes it. This arithmetic does not
set a freshness threshold, establish trusted time or prove live GitHub state. The snapshot can
become stale, so it must be refreshed against GitHub before M4 disposition. File identity and
heading presence do not prove that tests
passed or that a guide is usable; hosted results and actual human observations remain
separate evidence.

## Local-prototype threat model v1

This P7 release control consolidates Chimera's approved local-only trust boundary, current
controls and residual risks. Its machine result validates model structure and traceability;
it is not a penetration test, control-effectiveness proof, residual-risk acceptance or
security certification.

| ID | Requirement | Evidence |
|---|---|---|
| THREAT-001 | Declare the versioned model scope, assumptions, exclusions, assets, actors and trust boundaries for the single-operator trusted-local-host prototype | `docs/threat-model-v1.json`; human-readable `docs/THREAT_MODEL.md` |
| THREAT-002 | Give every threat a likelihood, impact, affected assets/boundaries, current controls, explicit residual risk and M4 engineering disposition | strict manifest validation and threat inventory |
| THREAT-003 | Map every control to declared requirement IDs and regular evidence files tracked in the exact candidate; record each referenced file's byte count and SHA-256 | `examples/release_threat_model.py`; reference/path negative tests |
| THREAT-004 | Preserve the no-sensitive-data, local-only, trusted-callback and synthetic-data boundaries; explicitly retain unsigned evidence, same-host access, no sandbox/timeout and mutable supply-chain limitations; never infer human acceptance | manifest scope/review fields and documentation assertions |
| THREAT-005 | Bind a canonical assessment to a full clean candidate and manifest digest; refuse malformed/noncanonical models, broken references, unsafe output and mismatched release-blocker dispositions | `tests/test_release_threat_model.py`; Python 3.11/3.12 CI assessment step |

`model_complete` means that the fixed model and its tracked references passed this repository
control. It does not mean that every mitigation was independently proven effective or that
the product is secure. A threat marked `must_fix_before_m4` makes the assessment nonzero while
retaining the record for review. M4/M5 decisions and residual-risk acceptance remain Leo's.

## Release performance baseline v1

This P7 engineering control measures one fixed synthetic local-prototype workload. It is a
regression budget, not a production service-level objective or physical-radio benchmark.

| ID | Requirement | Evidence |
|---|---|---|
| PERF-001 | Generate exactly 10,000 strict communications samples, run ten fresh integrated workflows through the public Python operator boundary behind `verify-link`, and preserve the expected final-sample COM-LINK-001 FAIL at 2.0 dB against 3.0 dB | `examples/release_performance.py`; workload/result tests |
| PERF-002 | Measure monotonic elapsed time for operator execution, ten complete handoff create/inspect round trips, and five dashboard workspace-snapshot openings over the ten valid runs | raw millisecond samples and p50/p95/max summaries in the versioned record |
| PERF-003 | Fail the control if operator p95 exceeds 3,000 ms, handoff p95 exceeds 1,000 ms, or dashboard-snapshot p95 exceeds 3,000 ms | exact-boundary assessment tests and Python 3.11/3.12 CI step |
| PERF-004 | Bind canonical JSON evidence to a full clean candidate commit checked before measurement and publication; record a non-identifying runtime environment; refuse output inside the checkout, existing output, or symbolic links | dirty/wrong candidate, output-boundary and canonical-reopen tests |
| PERF-005 | Label the fixture synthetic and state that results do not establish hardware performance, production capacity, concurrency, multi-user load or a service-level objective | record schema, CLI output and manual limits |

The operator metric excludes interpreter/CLI-process startup, and the dashboard metric does
not time HTTP or browser rendering. With ten operator/handoff samples and five dashboard
samples, nearest-rank p95 is deliberately the observed maximum. The fixed targets are
intentionally broad prototype regression alarms. Each candidate keeps
its raw timings and environment so M4 review can compare evidence rather than extrapolate one
runner into a capacity claim. Run IDs and timestamps vary by execution; only the workload and
assessment contract are fixed.

## Operator acceptance preparation v1

This repository-level P3/P4/P5 control prepares a persistent synthetic review workspace;
it is not a new trusted product-evidence schema and cannot record human acceptance.

| ID | Requirement | Evidence |
|---|---|---|
| ACCEPT-001 | Require a full lowercase commit SHA equal to a clean checked-out `HEAD`; create output outside the checkout and never replace an existing file, directory or symbolic link | candidate/dirty/missing-Git and publication-race tests |
| ACCEPT-002 | Persist separate PASS, natural-FAIL and explicitly synthetic-FAIL runs; reject malformed value, missing column and invalid unit before run state exists; preserve explicit missing-evidence `not_evaluated`/`unavailable` output | `examples/operator_acceptance_prep.py`; preparation regression |
| ACCEPT-003 | Prove completed resume preserves the five portable artifacts, repeated handoff exports are byte-identical and independently inspectable, and dashboard download bytes/headers agree with file export | canonical preparation record and integration assertions |
| ACCEPT-004 | Write one canonical UTF-8 engineering record with only relative paths, exact byte/SHA-256 identities for retained inputs/runs/handoffs/worksheet, twice-checked candidate identity, synthetic limits and explicit `pending_human_observation` acceptance state | record reopen/digest/path tests |
| ACCEPT-005 | Generate a separate unchecked worksheet whose keyboard, browser/device, screen-reader/WCAG, operator-usability, Leo-validation and phase-disposition fields remain unperformed/pending | worksheet truthfulness tests and manual inspection |
| ACCEPT-006 | Bind the generated worksheet to the prepared same-computer Linux/local-filesystem environment; require P3 source/fault-plan comparison and synthetic limitation, P4 JSON/HTML/handoff tracing, separate D-004–006 and P3/P4/P5 dispositions, and correction or an explicit scope/baseline change for critical blockers | worksheet environment/disposition contract tests; issue #25 |

The preparation command is verified in normal and optimized regression runs and as a
separate exact-checkout CI step on Python 3.11/3.12. Browser automation remains the dedicated
Chromium job. A 390-pixel emulated viewport is not a physical-device observation, and a
headless browser is not screen-reader/WCAG or human-usability acceptance.
Cross-platform assistive-technology evidence requires its own prepared supported arrangement;
the repository-level acceptance command does not establish one.

## Completed-run handoff bundle v1

Tracked in [issue #20](https://github.com/lvlunario/project-chimera/issues/20). This bounded P4 integration slice packages one already validated communications run for
portable audit handoff. It does not authenticate the producer or close P4.

| ID | Requirement | Evidence |
|---|---|---|
| HANDOFF-001 | Admit only a `CompletedLinkRun` whose request, evidence, bindings, canonical report and HTML agree | invalid/tampered source tests and existing completed-run adversarial suite |
| HANDOFF-002 | Emit a deterministic stored ZIP containing only a canonical manifest and the five canonical portable artifacts, with fixed order/metadata | byte-identical repeat export and archive-layout tests |
| HANDOFF-003 | Record exact artifact path, byte count and SHA-256 plus run/workflow/requirement/verdict identity in manifest schema v1 | manifest identity tests |
| HANDOFF-004 | Inspect with bounded regular-file reads; reject unexpected, duplicate, encrypted, compressed, malformed, changed or cross-inconsistent content | archive mutation and negative inspector tests |
| HANDOFF-005 | Refuse an existing or symbolic-link output and expose installed `export-link`/`inspect-link` commands without callbacks or journal access | CLI/output safety and isolated-wheel controls |
| HANDOFF-006 | Expose the byte-identical deterministic bundle for each validated dashboard run as a no-cache attachment; invalid/duplicate runs receive no route | direct WSGI and real-loopback HTTP download/reopen tests |

The exporter reconstructs bytes from the immutable validated view instead of copying the
workspace after validation. The inspector writes only its exact allowlisted entries into a
temporary private directory and reuses the completed-run agreement boundary. SHA-256 detects
content disagreement; it is not a signature, trusted timestamp, source attestation or proof
of physical measurement authenticity.

## Local completed-run dashboard v1

Tracked in [issue #19](https://github.com/lvlunario/project-chimera/issues/19), target M3
November 7. This is the first bounded P5 dashboard slice; end-to-end acceptance and Leo's
interface decisions remain open.

| ID | Requirement | Evidence |
|---|---|---|
| DASH-001 | Inspect at most 1,000 immediate entries in one explicit regular local workspace; follow no symbolic-link workspace or entry | discovery bound and symlink tests |
| DASH-002 | Cross-validate every candidate with `CompletedLinkRun`; require canonical lowercase UUID identity; expose no route for invalid or duplicate run IDs while keeping each rejected entry visible with a reason | tamper, alternate-UUID, invalid-entry and duplicate-ID tests |
| DASH-003 | Expose a deterministic versioned run index plus list → detail → canonical report/readable report/portable evidence/requirement-binding/handoff download navigation | WSGI API/navigation and installed-wheel controls |
| DASH-004 | Use semantic, script-free, keyboard-navigable HTML with visible text status, table headings/caption and restrictive response headers | accessible-markup/header tests |
| DASH-005 | Bind only IPv4 loopback, support GET only, enable no CORS or mutation endpoint, and snapshot the workspace before listener startup | method, CLI and server-boundary tests |
| DASH-006 | Exercise the complete list/detail/report/evidence/bindings journey over a real ephemeral loopback HTTP server and audit the declared semantic HTML contract without network/runtime dependencies | `tests/test_dashboard_http.py` |
| DASH-007 | Provide bounded, keyboard-navigable views for all validated, PASS, FAIL, synthetic and invalid entries without changing the immutable validated workspace or versioned API | index-view filter and invalid-query tests |
| DASH-008 | Preserve a truthful allowlisted originating view through run detail navigation so the operator can return to the same investigation set without redirects, cookies or mutable server state; reject a run/view mismatch | direct WSGI, real-loopback and installed-wheel return-navigation tests |
| DASH-009 | Exercise the real rendered dashboard in headless Chromium at desktop and 390-pixel mobile widths, including native keyboard focus/activation, filtered navigation, evidence inspection, handoff download/reopen, security headers and no horizontal page overflow | dedicated pinned-Playwright browser CI job and `browser_tests/test_dashboard_browser.py` |
| DASH-010 | On dashboard index and run-detail views, make the first focusable control a visible-on-focus page-specific bypass to the result/evidence region; give every index run UUID link a self-contained accessible name with verdict and synthetic-input state | structural target/name assertions and native Chromium Tab/Enter focus checks at desktop/mobile widths |

The dashboard is a read-only presentation of validated portable artifacts. It does not scan
recursively, watch for live changes, choose among duplicate identities or repair invalid
runs. It includes structural accessibility fundamentals and test-only automated Chromium
coverage, but has not completed manual-device, human-operator or screen-reader/WCAG
acceptance testing. No authentication, TLS, remote hosting, multi-user isolation, live
control or production WSGI claim is made.

## Read-only completed-run operator API v1

Tracked in [issue #18](https://github.com/lvlunario/project-chimera/issues/18), target M3
November 7. This begins P5 with a local inspection interface; it is not the accessible
dashboard, authentication, multi-user service or P5 gate closure.

| ID | Requirement | Evidence |
|---|---|---|
| API-001 | Reopen only regular, bounded request/evidence/binding/report/HTML artifacts without journals, databases or callback execution | `tests/test_api.py` reopen, size and symbolic-link controls |
| API-002 | Recompute the canonical report from reopened evidence/bindings and require agreement with request identity, input/fault provenance, threshold and saved JSON/HTML | cross-artifact tamper and synthetic/pass controls |
| API-003 | Expose versioned GET resources for compact run summary, canonical report JSON and deterministic report HTML | direct WSGI endpoint tests and installed-wheel control |
| API-004 | Provide no mutation endpoint or CORS permission; return 405 for non-GET methods and security/no-cache headers | method/header negative tests |
| API-005 | `chimera serve-link` binds only IPv4 loopback on an explicit bounded port and validates all artifacts before serving | CLI/parser/server-boundary tests |

The API reads one completed local directory into an immutable in-memory view at startup.
SHA-256 values prove byte identity, not authorship; an attacker able to coherently replace
all unsigned artifacts is outside this prototype boundary. No authentication, TLS, remote
binding, concurrent run index, live progress, production WSGI deployment or accessibility-
tested dashboard is claimed.

## Integrated communications operator workflow v1

Tracked in [issue #17](https://github.com/lvlunario/project-chimera/issues/17), target M2
October 17. This is a bounded local P3/P4 integration slice, not a dashboard or gate closure.

| ID | Requirement | Evidence |
|---|---|---|
| OPERATOR-001 | Accept regular-file, strict bounded communications CSV input, exact decimal threshold and optional regular-file strict synthetic fault plan | `tests/test_operator.py` passing/failing/malformed controls; `tests/test_operator_qa.py` non-regular source/plan refusal |
| OPERATOR-002 | Bind source, threshold, optional plan and journal plan identities into a saved canonical request before execution | request/resume identity tests |
| OPERATOR-003 | Execute through the owned durable journal, export only a completed exact-plan run, save/reopen immutable evidence and bindings, then generate reports without callback replay | integrated artifact and completed-resume tests |
| OPERATOR-004 | Produce portable evidence/binding JSON plus canonical report JSON and deterministic self-contained HTML without overwriting conflicting artifacts | artifact/reopen/output-conflict tests |
| OPERATOR-005 | Return 0 for PASS, 1 for a valid requirement FAIL, 2 for invalid input/non-verdict and 3 for output/storage/recovery failure | CLI integration tests and installed-wheel control |
| OPERATOR-006 | Resume only with the same saved request and existing journal; changed input/threshold/plan fails before pending callbacks, while existing matching artifacts are idempotent | changed-input and completed-resume tests; existing journal recovery suite |
| OPERATOR-007 | Reject symbolic-link output state and existing conflicting output; never mutate source telemetry | no-overwrite/symlink/source-preservation tests |
| OPERATOR-008 | Provide one executable candidate control that proves PASS, traceable synthetic FAIL, malformed-input refusal, idempotent completed resume, handoff reopen and dashboard/export byte agreement in normal and optimized Python | `examples.p34_candidate_demo`; `tests/test_p34_candidate_demo.py` |

The local output directory contains `request.json`, `journal.sqlite`, `evidence.sqlite`,
portable `evidence.json`/`bindings.json`, `report.json` and `report.html`. Content hashes are
identities, not signatures. Recovery preserves the P2 rule: a durably running/unknown task
requires investigation and is never retried automatically. Local paths and callbacks remain
trusted; this is not a multi-user service, hostile-directory sandbox or measured-radio claim.

## Reopened-evidence verification report v1

Tracked in [issue #15](https://github.com/lvlunario/project-chimera/issues/15), target M3
November 7. Bounded P4 implementation; not P4 gate closure or dashboard delivery.

| ID | Requirement | Evidence |
|---|---|---|
| REPORT-001 | Build a canonical versioned communications report only from validated `RunEvidence` and `RequirementBindings`; accept no callbacks | `tests/test_reports.py`, durable `examples.report_demo` |
| REPORT-002 | Identify the exact evidence, binding and canonical report bytes with SHA-256 content identities | fixed digest/round-trip tests and HTML evidence section |
| REPORT-003 | Require exact agreement among COM-LINK-001 Boolean assessment, validated link detail and derived-input identity | pass/fail/conflict/provenance tests |
| REPORT-004 | Represent blocked/missing detail as unavailable and `not_evaluated`/error; never infer pass | missing-evidence durable/report tests |
| REPORT-005 | Emit deterministic self-contained script-free HTML with escaped evidence strings and the canonical report JSON | deterministic HTML, XSS and external-resource tests |
| REPORT-006 | Bound report input to 4 MiB and reject malformed, duplicate, invalid-UTF-8-text or internally inconsistent documents | malformed/tamper/size tests and independent QA |

`VerificationReport` is the authoritative versioned JSON contract; `to_html()` is a
presentation generated from it. Both show content identities, not signatures. The optional
fault summary retains an explicit synthetic label plus source/plan/derived hashes. The HTML
does not embed complete telemetry bytes, authenticate a producer, establish build identity,
or replace the durable journal/evidence databases. Operator file export and dashboard use
remain later integration work.

## Deterministic synthetic faults v1

Tracked in [issue #13](https://github.com/lvlunario/project-chimera/issues/13), target M2
October 17. Bounded P3 implementation, not P3 gate closure or physical-system validation.

| ID | Requirement | Evidence |
|---|---|---|
| FAULT-001 | Strict versioned plan; unique one-based sample indices; finite ASCII-decimal replacement strings; bounded bytes/count/value lengths | `tests/test_faults.py` plan/shape/bound tests |
| FAULT-002 | Same source and canonical plan produce identical CSV bytes without source mutation, random state or decimal rounding | exact vector, order and low-precision-context tests |
| FAULT-003 | Invalid/changed source, missing target index or oversized output fails closed, never returns a valid fault result | invalid-source/identity/index tests; independent output-bound test in `tests/test_faults_qa.py` |
| FAULT-004 | Preserve synthetic label, procedure version, full fault plan/digest and source/derived identities in detached JSON | manifest/detachment tests |
| FAULT-005 | Persist fault provenance, Boolean check and failing-sample report through journal/export/store/reopen without replay; report input identity agrees with derived identity | `examples.fault_demo`, normal/optimized demo tests and installed-wheel control |

Literal replacements exercise software failure detection, not attenuation/channel physics.
`parse_link_csv` shares the existing file-loader validation contract; no new permissive parser.
Fault manifest generation recomputes the result; it is not an independently authenticated
artifact or source-byte bundle. Full source bytes and code-build provenance remain later work.

## Communications-link CSV adapter v1

September 21 bounded adapter/report evidence is in `tests/test_telemetry.py`. This begins
P3/P4 and integrates one synthetic CSV-to-durable-verdict/report path; it does not close
P2/P3/P4 or record PM acceptance.

| ID | Requirement | Current acceptance evidence |
|---|---|---|
| ADAPT-001 | Accept only a regular-file source with exact UTF-8 CSV columns `timestamp_utc,link_margin_db`; require at least one row | valid/schema/encoding and opened-descriptor non-regular-input tests |
| ADAPT-002 | Require exact UTC, strictly increasing timestamps and finite, unpadded ASCII-decimal dB values | timestamp/margin negative tests |
| ADAPT-003 | Bound input to 1 MiB and 10,000 samples before use | byte and row limit tests |
| ADAPT-004 | Identify exact input bytes with lowercase SHA-256 and reject changes before each load | identity/change and LF/CRLF tests |
| ADAPT-005 | Compare minimum margin with exact decimal arithmetic; invalid data/thresholds never become requirement FAIL | boundary, excessive-precision, malformed and threshold tests |
| ADAPT-006 | Journal ingestion/config/check, preserve threshold and input summary, export completed evidence, reopen immutable storage and reproduce verdict without callback replay | durable integration test and installed-wheel check |
| ADAPT-007 | Produce a versioned canonical JSON report containing input identity, exact threshold/minimum, verdict and every below-threshold sample in source order | report round-trip, detachment and exact-finding tests |
| ADAPT-008 | Run the report after a valid Boolean FAIL while keeping the requirement binding on the Boolean check; malformed ingestion blocks both | durable failed-report and malformed-control integration tests |
| ADAPT-009 | Ship passing, failing and malformed synthetic reference fixtures with expected outcomes | fixture tests and `examples.link_csv_demo` |

The ingestion manifest records content identity, byte/sample counts, time range, declared
dB unit and exact-decimal minimum as text. The separate report retains every failing sample
and reopens without telemetry access. It does not copy the complete source file or
authenticate its producer. User-supplied paths are trusted local files; live radios,
streaming data, signatures, fault injection, HTML and general reports remain outside this
slice.

## Per-task journal and bounded recovery

September 19 journal evidence is in `tests/test_journal.py`; September 20 bounded-resume
and commit-reconciliation evidence is in `tests/test_resume.py` and
`tests/test_commit_recovery.py`; completed-export evidence is in
`tests/test_journal_export.py`. None closes P2 or records PM acceptance.

| ID | Current journal evidence |
|---|---|
| RECOVER-001 | committed results are visible to the next task and survive reopen; SIGKILL preserves a running marker |
| RECOVER-002 | death after a synthetic effect yields needs_attention/running without callback retry; repeated inspection is idempotent |
| RECOVER-003 | September 20 bounded resume preserves terminal tasks, validates the exact plan, executes only a pending suffix, blocks descendants of prior failure and continues independent pending work |
| RECOVER-004 | non-finite result and KeyboardInterrupt stop scheduling and preserve attention-required state |
| RECOVER-005 | journal ownership spans callbacks; a second recovery/runner is refused while active and process death releases ownership |
| RECOVER-006 | creation, task-marker, exact terminal-payload, final-run, inspection and resume-claim commits reopen on a fresh connection after injected pre/post-COMMIT errors; callbacks execute at most once; conflicts become non-resumable; missing storage never claims durable attention |
| RECOVER-007 | only an exact-plan completed journal exports schema-v1 evidence with original identity/timestamps/order/dependencies/results; partial/conflicted/corrupt journals fail closed; reopen/export/storage/verdict handoff executes no callbacks |

Canonical changed-plan rejection, strict schema/state validation, immediate mutable-result
detachment, exceptions/blocking/independent continuation, empty runs and installed-wheel
inspection are also tested. RECOVER-003 has bounded synthetic evidence; integration and
PM acceptance remain pending. RECOVER-006 now has bounded synthetic reconciliation
evidence but remains unaccepted until the integrated P2 gate review.
RECOVER-007 now has bounded synthetic export/agreement evidence but remains unaccepted
until vertical integration and P2 review. The journal uses a separate
database from immutable completed evidence; cross-database atomic bundling is not claimed.

Planned P2 requirements STORE-001–004 and RECOVER-001–007 are defined in
[the storage/recovery contract](STORAGE.md) and tracked in
[issue #12](https://github.com/lvlunario/project-chimera/issues/12). Partial journal
evidence exists for RECOVER-001–007 above; no recovery requirement or P2 gate
is fully accepted. STORE-001–004 completed-artifact coverage is implemented below.

## Immutable completed-artifact storage v1

RECOVER-005 prerequisite (September 16): `tests/test_ownership.py` and independent
`tests/test_ownership_qa.py` verify the Linux/local-file ownership guard: second-owner
refusal outside SQLite transactions, exception/SIGKILL release, fork/exec descriptor
safety, same-inode alias contention and changed-path rejection. Installed-wheel
exclusion/release is checked in `scripts/verify_clean_install.sh`. Decision 0009 later
integrates the guard into the journal runner and inspect-only recovery. RECOVER-005
now spans runner, resume, reconciliation and export entry points; no phase gate closes
from primitive or bounded journal tests alone.

September 16: `tests/test_storage.py` and independently derived
`tests/test_storage_qa.py` exercise the first P2 slice (issue #12).

| ID | Current completed-artifact evidence |
|---|---|
| STORE-001 | process/connection reopen reproduces assessment without callback execution; multiple selected mappings preserve originals |
| STORE-002 | identical save is acknowledged; changed same-ID content conflicts; independent concurrent process saves serialize |
| STORE-003 | denied binding INSERT after run INSERT rolls back all artifacts/association; healthy retry succeeds |
| STORE-004 | schema version/definitions, JSON/digests and relationship corruption fail closed on reopen/read/write |

Installed-wheel storage round trip is in `scripts/verify_clean_install.sh`.
Process restart tests are not power-loss durability, resumable execution, authenticity
or full procedure/input provenance evidence. Candidate results belong in the daily log.

| ID | Requirement | Acceptance test |
|---|---|---|
| CORE-001 | Reject duplicate or empty task IDs before execution | test_invalid_ids |
| CORE-002 | Reject missing dependencies before execution | test_missing_dependency |
| CORE-003 | Reject cycles before any side effects | test_cycle_preflight |
| CORE-004 | Execute a dependency before its consumer in deterministic order | test_order |
| CORE-005 | Block all descendants of a failed task | test_failure_propagates |
| CORE-006 | Continue independent tasks after failure | test_failure_propagates |
| CORE-007 | Propagate user interrupts | test_interrupt |
| CORE-008 | Allow an empty workflow | test_empty |
| CORE-009 | Preserve validated dependencies when caller-owned sequences change | test_dependency_mutation_preserves_validated_plan |

Tests live in tests/test_engine.py. These cover the prototype kernel only.
Phase P1 also requires evidence serialization, package installation, CLI input and CI.

## Completed-run evidence v1

Tracked in [issue #3](https://github.com/lvlunario/project-chimera/issues/3).
The mutable-dependency regression is [defect #4](https://github.com/lvlunario/project-chimera/issues/4).

| ID | Requirement | Acceptance test (tests/test_evidence.py unless noted) |
|---|---|---|
| EVID-001 | Record schema version 1, unique run UUID, UTC start/finish and ordered outcomes; reload without running tasks | test_round_trip, test_empty_and_generator |
| EVID-002 | Preserve failure errors, dependency IDs, blocked outcomes and independent results | test_failed_blocked_and_independent |
| EVID-003 | Reject malformed/unknown schema, inconsistent outcomes and non-JSON/lossy values | test_reject_invalid_document, test_reject_lossy_values; negative tests in test_evidence_qa.py |
| EVID-004 | Snapshot remains unchanged after caller mutations; preserve validated dependency plan | test_snapshot_is_detached; test_caller_dependency_mutation_cannot_change_validated_plan in test_evidence_qa.py |
| EVID-005 | Invalid graphs execute no actions; interrupts never become completed evidence | test_preflight_and_interrupt |

Local verification and independent QA recorded in the daily log. These are task
execution outcomes, not requirement pass/fail verdicts. Subsequent versioned contracts add
communications-input identity, requirement bindings and durable storage; authenticated
producer/build provenance remains outside the current prototype boundary.

## Packaging

Tracked in [issue #5](https://github.com/lvlunario/project-chimera/issues/5).

| ID | Requirement | Acceptance evidence |
|---|---|---|
| PACK-001 | Install as `project-chimera` on supported Python 3.11+ with no runtime dependencies | `scripts/verify_clean_install.sh`: distribution metadata and dependency check |
| PACK-002 | Import the public API from an isolated environment outside the checkout | clean-install source-path guard and evidence round trip |
| PACK-003 | Provide an installed `chimera-demo` entry point with expected synthetic failure/blocking behavior | clean-install demo output assertions |
| PACK-004 | Leave the repository and host environment unchanged by clean-install verification | temporary source/build/venv with exit cleanup; worktree inspection |

Python 3.12.14 is locally verified. Python 3.11/3.12 hosted installation evidence
is linked below under CI; each new candidate must pass its own matrix.

## Continuous integration

Tracked in [issue #6](https://github.com/lvlunario/project-chimera/issues/6).

| ID | Requirement | Acceptance evidence |
|---|---|---|
| CI-001 | Run every pull request and development/main push on Python 3.11 and 3.12 | GitHub Actions `test` workflow matrix |
| CI-002 | Execute the full regression suite and isolated wheel-install check in each job | workflow steps and successful job logs |
| CI-003 | Use read-only repository permissions, no persisted checkout credential and bounded execution | workflow `permissions`, checkout setting, timeout and concurrency |
| CI-004 | Pin official third-party Actions to reviewed commit SHAs | checkout v5.1.0 and setup-python v6.3.0 `uses` references; `tests/test_ci_workflow.py` |

CI-001–004 are verified on development commit `35f3558d` by
[test run 34744334003](https://github.com/lvlunario/project-chimera/actions/runs/34744334003):
both Python jobs and every named step completed successfully. Inspected logs recorded
31 tests in each job (3.11: 0.006 seconds; 3.12: 0.007 seconds), installed version
`0.1.0.dev0` from the respective temporary venv `site-packages`, and
`clean-install: passed`. This evidence does not close P1 or imply PM acceptance.

## Declarative workflow CLI

Tracked in [issue #7](https://github.com/lvlunario/project-chimera/issues/7).

| ID | Requirement | Acceptance test |
|---|---|---|
| CLI-001 | Load only regular-file, strict, versioned UTF-8 JSON with bounded bytes, tasks, dependencies, IDs and values | `test_workflow.py` invalid-document/task/size and opened-descriptor non-regular-input tests; `test_cli.py` no-output FIFO refusal |
| CLI-002 | Execute only allowlisted synthetic `emit` and `fail` operations; never import or evaluate workflow-supplied code | parser operation/field tests and independent QA negative tests |
| CLI-003 | Validate graph errors before execution and avoid producing completed evidence for invalid input | `test_invalid_graph_returns_two_without_evidence` |
| CLI-004 | Write reloadable completed-run evidence without overwriting an existing path | CLI success/failure/overwrite tests and clean-install check |
| CLI-005 | Return 0 for all-success, 1 for completed unsuccessful runs, 2 for input/graph/usage errors, and 3 for output errors | `test_cli.py` and independent QA exit-code tests |

The CLI converts a declaration into the existing trusted in-process kernel. Current
operations are intentionally side-effect-free; this is not a sandbox for arbitrary
Python and does not yet ingest engineering telemetry.

## Requirement verdict interpretation

Tracked in [issue #9](https://github.com/lvlunario/project-chimera/issues/9).
Implemented as a separate Python API; existing task status, snapshot v1 and CLI
exit codes remain unchanged. `all_passed` covers only explicitly selected requirements.

| ID | Requirement | Acceptance test in tests/test_verdicts.py |
|---|---|---|
| VERDICT-001 | Require explicit nonempty string requirement/task identifiers and deterministic ordering | test_invalid_bindings; test_boolean_verdicts_and_report_continuation |
| VERDICT-002 | Exact boolean success produces pass/fail; execution/nonboolean errors never pass; missing/blocked means not_evaluated | test_boolean_verdicts_and_report_continuation; test_non_boolean_values_are_errors; test_error_blocked_and_missing |
| VERDICT-003 | Reload and assess without executing or modifying evidence | test_round_trip_does_not_execute |
| VERDICT-004 | Return detached immutable outcomes tied to run, task and requirement | test_binding_copy_and_immutable_result; test_round_trip_does_not_execute |
| VERDICT-005 | all_passed requires a nonempty selection with only pass verdicts | test_empty_is_not_pass; test_complete_pass; negative outcome tests |

The clean-install script also exercises the installed verdict API after snapshot reload.
Versioned requirement bindings are implemented below. Subsequent communications integration
adds bounded input/procedure identity and operator verdict exit codes; measured-data
validation and authenticated provenance remain open. This is not PM acceptance.

## Requirement-binding artifact v1

Tracked in [issue #10](https://github.com/lvlunario/project-chimera/issues/10).

| ID | Requirement | Acceptance test |
|---|---|---|
| BIND-001 | Serialize an exact schema-versioned requirement-to-task mapping and reload it without task execution | `test_mapping_round_trip_is_canonical_and_detached`; `test_serialized_bindings_identify_assessment` |
| BIND-002 | Reject malformed structure, duplicate fields/requirement IDs, unsupported versions and empty/non-string IDs | `test_rejects_invalid_documents`; `test_rejects_non_mapping_and_non_string_mapping_ids` |
| BIND-003 | Canonicalize by requirement ID so equivalent mappings have identical JSON and SHA-256 identity | `test_equivalent_order_has_same_json_and_digest`; `test_json_is_utf8_stable` |
| BIND-004 | Tie each assessment to both the completed run ID and exact binding content identity | `test_serialized_bindings_identify_assessment`; installed-wheel verification |

The SHA-256 value identifies canonical content; it is not a signature and does not prove
who approved the mapping. Bindings remain a separate artifact from completed-run schema v1,
avoiding a silent schema change. Requirement text, thresholds, procedure/configuration identity,
input hashes, signatures and durable multi-artifact storage remain P2/P4 work.

CLI-001–005 are verified on development head `1ea07c7e` by 49 local tests,
independent negative-path QA, isolated installed-wheel execution and
[hosted run 34753672209](https://github.com/lvlunario/project-chimera/actions/runs/34753672209)
on Python 3.11/3.12. The preceding run's publication-mode failure and corrective
evidence are preserved in the daily log. This does not close P1 or imply PM acceptance.
