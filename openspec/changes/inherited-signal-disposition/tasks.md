# Tasks

## 1. Reset the inherited disposition

- [ ] 1.1 `tests/conftest.py`'s inherited-values block resets `SIGINT` to
      `signal.default_int_handler` and `SIGTERM` to `SIG_DFL` when either is inherited ignored, and
      says why. Verified when the six cases of `test_signal_installation_already_owns_restoration`
      and `test_process_handoff_already_owns_reaping_and_pipes`, started with both signals ignored,
      pass; before the reset they gave one pass and four failures and were stopped at 110 s.

## 2. Pin the reset

- [ ] 2.1 `tests/architecture/test_pytest_configuration.py` starts a child pytest with `SIGINT` and
      `SIGTERM` ignored and one xdist worker, whose case asserts the interactive dispositions.
      Verified when it passes, and fails with the reset removed.

## 3. Check the Change

- [ ] 3.1 The touched files pass the repository's ruff check and format, each stays within 500
      effective lines, and `openspec validate --all --strict` passes.

## Workflow follow-up

- Take the independent review of the lane head, then run the full proof at the archived head in one
  host ticket; landing waits for the owner's word.
