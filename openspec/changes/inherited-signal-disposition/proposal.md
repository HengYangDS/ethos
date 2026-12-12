# Proposal

## Why

The unit suite's verdict depends on the `SIGINT` disposition it inherits. A process started as an
asynchronous job of a shell without job control (`nohup … &` in a script) inherits `SIGINT` ignored;
CPython keeps an inherited ignore instead of installing `default_int_handler`, and
`defer_interruptions` (`src/ethos/adapters/process.py`) installs its handler only for a signal whose
handler is callable, which is correct: the launcher asked for that signal to be ignored. The cases
in `tests/unit/adapters/test_process.py` that deliver `SIGINT` to the main thread then see it
discarded. Two proofs of one head failed `unit-architecture` this way on 2026-12-12 (payloads
`4ea03696` and `b0651ec4`, one case each, `DID NOT RAISE KeyboardInterrupt`), as did a run on
2026-12-08 in lane `20261207-nested-cancellation`, while the same tree passed once the start was
changed. Reproduced in this lane with `--maxfail=10` and no workers: started with `SIGINT` ignored,
the six cases of `test_signal_installation_already_owns_restoration` and
`test_process_handoff_already_owns_reaping_and_pipes` gave one pass and four failures before a 110 s
bound stopped the run; started with the default, all six passed in 0.09 s.

## What Changes

- The suite restores the interpreter's own `SIGINT` handler, `default_int_handler`, in place of an
  inherited ignore, once before xdist starts its workers. The suite's verdict no longer depends on
  whether its run inherited `SIGINT` ignored.
- An architecture case pins it in the controller and in a worker, against a control run without the
  suite's `conftest.py` that shows the ignore reaching the case.
- A unit case pins the product property the design relies on: `defer_interruptions` leaves an
  inherited ignore in place. After the restoration no other case meets one.
- No product code, declared parameter or contract changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: the observable behaviour under test is unchanged, so the Change carries no spec delta.

## Impact

`tests/conftest.py` (the restoration, beside the other values every case and its children inherit),
`tests/architecture/test_pytest_configuration.py` (the case that pins it, through the file's shared
child-run helper) and `tests/unit/adapters/test_process.py` (the product property).

Out of scope:

- `SIGTERM`, which neither an asynchronous list nor `nohup` ignores. The cases that deliver it
  install their own handler first: with `SIGTERM` ignored, all 47 cases of `test_process.py` pass.
- `SIGHUP` and `SIGQUIT`, which the product does not handle.
- An inherited signal mask. A blocked `SIGINT` still fails the signal cases, and no known launcher
  blocks it.
- A proof's own start, which may stay an asynchronous job once the suite no longer depends on it.
