# Tasks: repairing the confirmed review findings

## 1. Repair the five confirmed defects

- [x] 1.1 `retirement_failure` maps `sqlite3.Error` to `lease_store_unavailable:<branch>` with
      its store diagnostic, and both `apply_operation` and `execute_retirement_operation` catch
      `sqlite3.Error`; a regression in `tests/unit/lanes/retirement/test_operation.py` raises
      `sqlite3.OperationalError` from the observation and asserts the blocked report, the gap,
      the diagnostic and no store message; the file passes.
      Done in `abbfa9a20`; `test_a_busy_state_store_blocks_the_retirement_with_the_registered_gap`
      passes in the focused run of 2026-12-17 22:22.
- [x] 1.2 `publication_request_gaps` refuses two `refs/tags/` targets with
      `publication_target_ref_multiple`, registered in `gaps.toml`; a regression asserts the
      refusal for two tags, the empty list for two heads, and the registry test passes.
      Done in `abbfa9a20`; `test_two_tag_targets_are_refused_and_two_heads_are_admitted` passes
      in the focused run of 2026-12-17 22:22.
- [x] 1.3 `_native_hook_configuration` selects `HEAD:<path>` by `path in incumbent`; a regression
      in `tests/unit/adapters/repo/hook/test_admission.py` commits the policy, stages an extend
      target, and asserts the hook passes.
      Done in `abbfa9a20`; the regression failed on the unfixed code and passes on the fix.
- [x] 1.4 `Outcome.combine` drops the non-matching fallback; `test_outcome.py` asserts the empty
      action for a blocked part without one.
      Done in `abbfa9a20`; `tests/unit/kernel/test_outcome.py` and
      `tests/unit/kernel/test_outcome_aggregators.py` pass in the focused run of 2026-12-17 22:22.
- [x] 1.5 `run_command` folds environment names only on `os.name == "nt"`; the existing
      parametrised test uses exact-case names and a new regression pins POSIX exact matching and
      the `nt` fold.
      Done in `abbfa9a20`; `tests/unit/adapters/test_process.py` passes in the focused run of
      2026-12-17 22:22.

## 2. Verify the whole batch

- [x] 2.1 The focused test files pass together and ruff check and format pass on every touched
      file with `.config/checks/ruff/ruff.toml`.
      Six focused files ran together on `abbfa9a20` at 22:22 (146 passed in 82.24s); ruff check
      and format pass were run by `commit-change.zsh` on the same commit.
- [x] 2.2 The architecture tests pass on the lane's content (gap registry, decision density,
      code size, owned literals).
      `arch-tests.zsh rdf3` passed all four parts on content `ca2b59e0` (45 files, all passed,
      2026-12-17 22:11), the tree `abbfa9a20` committed.

## 3. Review

- [x] 3.1 The lane's model review and triage answer each finding.
      Review `f60902482..abbfa9a20` completed with 0 comments (2026-12-17 22:19); the triage is
      `proof/review-f60902482-abbfa9a20.triage.md`.

## Workflow follow-up

- The Change is archived and the full proof passes on the archived head. It is no task box: a box
  that only the proof can tick would keep the Change from its archive.
