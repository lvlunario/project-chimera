# CodeQL alert triage — December 2, 2026

## Disposition

The first Python CodeQL analysis produced four pull-request annotations for
`py/overly-permissive-file`, all in `tests/test_release_review_archive.py`. They share one root
cause: two test-only race-injection wrappers copied `os.open`'s `mode=0o777` default and forwarded
that literal even when production code called `os.open` without a mode.

This is not a demonstrated production archive-permission defect. The wrappers simulate parent
directory replacement around existing-file and directory opens; product code did not request a
world-writable created file at these sites. The finding nevertheless exposed an inaccurate test
double and is corrected rather than suppressed.

## Finding inventory

| GitHub alert | PR annotation | Original test line | Disposition |
|---|---|---:|---|
| Code scanning #1 | `4737670605` | 477 | Same wrapper root cause; remediated in `3241f62` |
| Code scanning #2 | `4737670652` | 478 | Same wrapper root cause; remediated in `3241f62` |
| Code scanning #3 | `4737670724` | 718 | Same wrapper root cause; remediated in `3241f62` |
| Code scanning #4 | `4737670794` | 719 | Same wrapper root cause; remediated in `3241f62` |

Commit `3241f62dc2d429ad786b75a4c99ddff76e67fd2b` introduces a private sentinel for an omitted
mode. Each wrapper now calls the original two-argument form when mode was omitted and forwards
every explicitly provided mode unchanged, with or without `dir_fd`. This preserves real
`os.open` semantics, including original exceptions and umask behavior, while removing the false
world-writable dataflow.

## Verification

- 6/6 archive tests passed normally and under optimized Python.
- 362/362 full tests passed normally and under optimized Python.
- Clean isolated-wheel installation, `compileall` and `git diff --check` passed.
- Push CodeQL run 46860571681 and PR CodeQL run 46860581262 completed successfully. The corrected
  PR check reported `annotations_count: 0` and “No new alerts in code changed by this pull
  request”; the preceding check reported four annotations.
- Push test run 46860571829 and PR test run 46860581339 completed successfully across Python
  3.11/3.12 normal and optimized suites, retained release controls, clean install and Chromium.
- Two independent reviewers confirmed the sentinel preserves omitted and explicit mode behavior.

No new CodeQL pull-request annotation appeared after the correction. The available connector does
not expose authenticated repository-wide code-scanning alert status, so the zero-annotation PR
check does not prove GitHub has marked alerts #1–#4 closed or that the repository has zero alerts.
Issue #39 remains open until that final state is observed through an authorized alert inventory.

## Boundary

This is test-harness remediation and static-analysis triage. It is not proof of vulnerability
absence, dependency scanning, penetration testing, security certification, residual-risk
acceptance, branch-protection enforcement, M4/M5 approval or release authority. Product/runtime
code, dependencies, exact retained candidate `b6b6878…178671`, v4 evidence and pending sponsor
decisions are unchanged.
