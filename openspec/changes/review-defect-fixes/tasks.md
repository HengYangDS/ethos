# Tasks: repairing the confirmed review findings

## 1. Repair the five confirmed defects

- [ ] 1.1 `retirement_failure` maps `sqlite3.Error` to `lease_store_unavailable:<branch>` with
      its store diagnostic, and both `apply_operation` and `execute_retirement_operation` catch
      `sqlite3.Error`; a regression in `tests/unit/lanes/retirement/test_operation.py` raises
      `sqlite3.OperationalError` from the observation and asserts the blocked report, the gap,
      the diagnostic and no store message; the file passes.
- [ ] 1.2 `publication_request_gaps` refuses two `refs/tags/` targets with
      `publication_target_ref_multiple`, registered in `gaps.toml`; a regression asserts the
      refusal for two tags, the empty list for two heads, and the registry test passes.
- [ ] 1.3 `_native_hook_configuration` selects `HEAD:<path>` by `path in incumbent`; a regression
      in `tests/unit/adapters/repo/hook/test_admission.py` commits the policy, stages an extend
      target, and asserts the hook passes.
- [ ] 1.4 `Outcome.combine` drops the non-matching fallback; `test_outcome.py` asserts the empty
      action for a blocked part without one.
- [ ] 1.5 `run_command` folds environment names only on `os.name == "nt"`; the existing
      parametrised test uses exact-case names and a new regression pins POSIX exact matching and
      the `nt` fold.

## 2. Verify the whole batch

- [ ] 2.1 The focused test files pass together and ruff check and format pass on every touched
      file with `.config/checks/ruff/ruff.toml`.
- [ ] 2.2 The architecture tests pass on the lane's content (gap registry, decision density,
      code size, owned literals).

## Workflow follow-up

- [ ] 3.1 The lane's model review and triage answer each finding; the Change is archived and the
      full proof passes on the archived head.
