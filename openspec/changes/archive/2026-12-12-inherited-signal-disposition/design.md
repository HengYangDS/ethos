# Design

## Context

See proposal.md (Why) for the failure and its cause. Four facts of POSIX, CPython and the suite's
runner decide the approach:

- An ignored disposition survives `fork` and `exec`; a caught one returns to the default at `exec`.
  So a pytest controller that finds `SIGINT` ignored passes the ignore to every xdist worker it
  starts, and one that has installed a handler passes the default instead.
- CPython installs `signal.default_int_handler` for `SIGINT` at start-up only when it inherits the
  default; it leaves an inherited ignore in place. No other signal has an interpreter default.
- `signal.signal` may only be called from the main thread. xdist 3.8 starts its workers through
  execnet's `main_thread_only` model, so a worker imports `conftest.py` on its main thread.
- `tests/conftest.py` sets what every case and its children inherit in one module-level block. It
  runs in the controller before xdist starts its workers, and again in each worker, where it finds
  the values already in place: hidden Git configuration, no prompt, the bytecode prefix, absolute
  tool supplies and no inherited actor. The `SIGINT` handler is one more inherited value of the
  same kind.

## Goals / Non-Goals

Goals:

- A case that delivers `SIGINT` to its own process sees the interpreter's own handler, whether the
  run was started in the foreground, as an asynchronous job, or by `ethos prove` under either.

Non-Goals:

- Changing what the product does with an inherited ignore. `defer_interruptions` installing nothing
  for an ignored signal is the product honouring its launcher; a unit case now pins it.
- Normalising other signals or the signal mask; proposal.md (Impact) names each and why.

## Decisions

**The suite owns the restoration, in the existing inherited-values block.** It runs at conftest
import in the controller, so the workers inherit the default and their interpreters install
`default_int_handler` themselves. Alternatives considered:

- The product resets the dispositions for the gate commands `ethos prove` starts. Rejected: the
  ignore is the launcher's instruction, and the product would stop honouring it in production to
  serve a property of its own test suite.
- `defer_interruptions` installs `postpone` for an ignored signal too. Rejected for the same reason:
  it would turn a signal the caller ignores into a deferred interruption.
- Every launcher resets the dispositions before it starts a proof. Rejected: a rule each starter
  must remember, while the dependency is the suite's; a start that forgets it still fails two real
  assertions.
- Skipping the signal cases when the disposition is ignored. Rejected: it hides the assertions the
  proof exists to run.

**Restore `SIGINT` only, and only in place of an ignore.** `SIGINT` is the one signal whose start-up
state the interpreter itself decides, and the one an asynchronous list ignores. `SIGTERM` has no
interpreter default and the cases that deliver it install their own handler first, so resetting it
would serve no case. A callable handler that a harness or plugin installed is left alone, and on the
common path, where `SIGINT` is not ignored, `signal.signal` is not called at all.

**One parametrized child run pins it, with a control.** The architecture case starts a child pytest
through a short launcher that ignores `SIGINT` and then execs the interpreter. With the suite's
`conftest.py` loaded as a plugin it runs one case without workers, where the controller runs it,
and with one xdist worker, the path the gate takes; both must see `default_int_handler`. Without the
plugin the same case must fail, which shows that the ignore reaches it and that the other two runs
are not passing by accident. With the restoration removed, the first two fail.

## Risks / Trade-offs

- [A suite started with `SIGINT` ignored becomes interruptible by `SIGINT`] → The run is a test run,
  and the product's own behaviour is unchanged. A background job is outside the terminal's
  foreground process group, so a keyboard interrupt does not reach it either way; a `SIGINT` sent
  on purpose now stops the suite, as it does for a foreground run.
- [A cancelled gate ends differently] → When the product cancels a gate, `_terminate_commands`
  (`src/ethos/adapters/process.py`) sends `SIGINT` to the gate's process group before it closes the
  group. A suite that inherited the ignore used to disregard it until the close; it now stops at
  once with `KeyboardInterrupt`, as a suite started in the foreground already did.
- [A worker that imported `conftest.py` off its main thread while `SIGINT` was ignored would fail at
  import with `ValueError`] → It cannot be ignored there: the controller restores it before any
  worker starts, and xdist 3.8 imports on the main thread. A change of either would show at the
  first run, not silently.
- [The child runs cost about eight seconds together] → Three cases in the architecture tier, which
  already starts child pytest runs; a single run could not show both paths and the control.
