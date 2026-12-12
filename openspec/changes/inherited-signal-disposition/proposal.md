# Proposal

## Why

The unit suite's verdict depends on the signal dispositions it inherits. A process started as an
asynchronous job of a shell without job control (`nohup … &` in a script) inherits `SIGINT`
ignored; CPython keeps an inherited ignore, and `defer_interruptions`
(`src/ethos/adapters/process.py`) installs its handler only for a signal whose handler is callable,
which is correct: the launcher asked for that signal to be ignored. The cases in
`tests/unit/adapters/test_process.py` that deliver `SIGINT` to the main thread then see it
discarded. Two proofs of one head failed `unit-architecture` this way on 2026-12-12 (payloads
`4ea03696` and `b0651ec4`, one case each, `DID NOT RAISE KeyboardInterrupt`), as did a run on
2026-12-08 in lane `20261207-nested-cancellation`, while the same tree passed once the start was
changed. Reproduced in this lane: started with `SIGINT` ignored, the six cases of
`test_signal_installation_already_owns_restoration` and
`test_process_handoff_already_owns_reaping_and_pipes` gave one pass and four failures before the
110 s bound stopped the run; started with the default, all six passed in 0.09 s.

## What Changes

- The suite resets `SIGINT` and `SIGTERM`, the two signals the product's process module handles, to
  the dispositions an interactive start gives them when it finds either inherited ignored, once,
  before xdist starts its workers. A test's verdict no longer depends on how its run was started.
- An architecture case pins it: a child run started with both signals ignored observes the
  interactive dispositions in its cases.
- No product code, declared parameter or contract changes. The product keeps honouring an inherited
  ignore.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: the observable behaviour under test is unchanged, so the Change carries no spec delta.

## Impact

`tests/conftest.py` (the reset, beside the other values every case and its children inherit) and
`tests/architecture/test_pytest_configuration.py` (the case that pins it). Out of scope: `SIGHUP`
and `SIGQUIT`, which the product does not handle and which `nohup` and an asynchronous list ignore
on purpose; and a proof's own start, which may stay an asynchronous job once the suite no longer
depends on it.
