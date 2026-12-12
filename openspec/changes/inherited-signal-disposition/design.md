# Design

## Context

See proposal.md (Why) for the failure and its cause. Three facts of POSIX and CPython decide the
approach:

- An ignored disposition survives `fork` and `exec`; a caught one returns to the default at `exec`.
  So a pytest controller that finds `SIGINT` ignored passes the ignore to every xdist worker it
  starts, and one that has installed a handler passes the default instead.
- CPython installs `signal.default_int_handler` for `SIGINT` at start-up only when it inherits the
  default; it leaves an inherited ignore in place.
- `signal.signal` may only be called from the main thread.

`tests/conftest.py` already sets what every case and its children inherit in one module-level block
that runs once in the controller before xdist starts its workers: hidden Git configuration, no
prompt, the bytecode prefix, absolute tool supplies and no inherited actor. The signal disposition
is one more inherited value of the same kind.

## Goals / Non-Goals

Goals:

- A case that delivers `SIGINT` or `SIGTERM` to its own process sees the disposition an interactive
  start gives it, whether the run was started in the foreground, as an asynchronous job or by
  `ethos prove` under either.

Non-Goals:

- Changing what the product does with an inherited ignore. `defer_interruptions` installing nothing
  for an ignored signal is the product honouring its launcher.
- Normalising other signals. Only `SIGINT` and `SIGTERM` are handled by the product; `SIGHUP` and
  `SIGQUIT` stay as inherited, so `nohup` still protects a run from a hangup.

## Decisions

**The suite owns the reset, in the existing inherited-values block.** The reset runs at conftest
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

**Reset only an ignored disposition, to what an interactive start gives.** `SIGINT` returns to
`signal.default_int_handler`, `SIGTERM` to `SIG_DFL`. A callable handler that a harness or plugin
installed is left alone, and on the common path, where nothing is ignored, `signal.signal` is not
called at all, so a process that loads the module off its main thread is unaffected.

**One child run pins it.** The architecture case starts a child pytest through a short launcher that
ignores both signals and then execs the interpreter, loads the suite's conftest as a plugin, and
runs one case under one xdist worker, the path the gate takes. The case asserts both dispositions,
so removing the reset turns it red.

## Risks / Trade-offs

- [A test run started with `SIGINT` ignored becomes interruptible by `SIGINT`] → The run is a test
  run, and the product's own behaviour is unchanged. A background job is outside the terminal's
  foreground process group, so a keyboard interrupt does not reach it either way; a deliberate
  `kill -INT` now stops the suite, as it does for a foreground run.
- [The child run costs a few seconds and one worker] → It is one case in the architecture tier,
  which already starts child pytest runs; a controller-only run would not cover the workers' path.
