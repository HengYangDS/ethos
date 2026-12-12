# Tasks

## 1. Restore the interpreter's handler

- [x] 1.1 `tests/conftest.py`'s inherited-values block restores `signal.default_int_handler` in
      place of an inherited `SIGINT` ignore, and says why. Verified: started with `SIGINT` and
      `SIGTERM` ignored, the 47 cases of `tests/unit/adapters/test_process.py` pass with no workers
      and with two. Before the restoration, the six signal cases, run with `--maxfail=10` and no
      workers, gave one pass and four failures and were stopped at 110 s.
- [x] 1.2 `test_process.py`'s `test_deferral_leaves_an_ignored_interrupt_ignored` pins that
      `defer_interruptions` leaves an inherited ignore in place. Verified: it passes.

## 2. Pin the restoration

- [x] 2.1 `tests/architecture/test_pytest_configuration.py` starts a child pytest with `SIGINT`
      ignored three times: with the suite's `conftest.py` and no workers, with it and one worker,
      and without it as the control. Verified: all three pass; with the restoration removed, the
      first two fail and the control still passes.

## 3. Check the Change

- [x] 3.1 The touched files pass the repository's format check and ruff check, ty finds nothing
      new in them, each stays within 500 effective lines, the source budget passes, and `openspec validate --all --strict` passes.

## 4. Answer the independent review

- [x] 4.1 The review's one risk and its findings on wording are answered in the code and the
      documents above: the restoration covers `SIGINT` alone, the pinning case adds the controller
      path and a control, the shared helper always removes the inherited `PYTHONPATH`, and the
      documents state the reproduction's options, the cancelled-gate behaviour and the limits. The
      helper's bound is 120 s for every caller, the bound the case that loads the suite already
      used.

## Workflow follow-up

- Run the full proof at the archived head in one host ticket, started with `SIGINT` ignored as the
  Change's acceptance; landing waits for the owner's word.
