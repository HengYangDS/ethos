## 1. Bind the empty process table

- [x] 1.1 `tests/conftest.py`'s `_hermetic_process_environment` binds
      `retirement.process_commands` and `apply.process_commands` to `_no_processes` (returns `""`),
      and leaves both unbound for an item that carries `host_process_table`; the fixture's docstring
      says why.
- [x] 1.2 `.config/checks/pytest/pytest.toml` declares `host_process_table: the test proves the
      host's real process table; the hermetic binding leaves it unbound.` in `markers`, so the
      configuration's `strict = true` admits it.

## 2. Mark the tests that prove the real observation

- [x] 2.1 One run of the affected area with the empty table as the default names every test that
      needs the host table. Seven decorators in three files: `test_exit.py`'s
      `test_a_running_process_that_uses_the_runtime_blocks_the_exit`; `test_retirement.py`'s
      `test_unknown_operational_observation_defers_cleanup`,
      `test_process_observer_resolves_native_authority` and
      `test_live_native_process_keeps_generation_until_exit`; `test_retirement_listing.py`'s
      `test_a_listing_can_leave_out_one_process`,
      `test_a_failing_process_lister_leaves_consumers_unknown` and
      `test_a_host_without_a_process_lister_removes_no_generation`. No other test takes it.
- [x] 2.2 Removing the marker from each marked test makes it fail on the empty table (observed for
      all seven in the run that named them, 2026-12-10 06:44, `--maxfail=200`), and with the markers
      in place the three files pass: 15, 35 and 31 passed.

## 3. Prove the Change

- [ ] 3.1 The affected area (90 files under `tests/unit/adapters/repo/{hook,runtime}`,
      `tests/unit/adapters/store/retention` and `tests/unit/adoption`) passes with the empty table
      and the markers in place, and passes with the product's probe forced to refuse for every
      unmarked case.
- [ ] 3.2 `openspec validate --all --strict` reports no gap for this Change, and the lane's
      formatter reports no diff.

## Workflow follow-up

- Take the independent review of the whole lane head after this Change's code is in it, then run the
  full proof at the archived head in one host ticket and land through the kit's chain.
