## Context

Retirement inside the product observes the host's processes once per call
(`process_commands`, `src/ethos/adapters/repo/runtime/retirement.py:64-77`): `ps` under a 15 s
bound, refusing `hook_runtime_consumers_unknown` on a non-zero exit or any stderr, by design (a
probe that cannot read must not conclude that nothing is running). `retire_generations` and
`exit_plan` read it through that name; `ethos.adapters.store.retention.apply` imports it directly
for its writer check.

The unit suite therefore inherits the host's state twice over: by load (the probe times out, or `ps`
writes to stderr) and by content (a process of this host that names a temporary generation makes the
product keep it, correctly). Both make a test's verdict depend on what else the machine runs. The
suite's own hermeticity fixture (`tests/conftest.py`, `_hermetic_process_environment`) already binds
identity, Git config, telemetry and proof admission for the same reason; the process table was the
one host observation left open.

## Goals / Non-Goals

Goals:

- A unit test's verdict on retirement, exit and pin behaviour no longer depends on the host's
  processes.
- The tests that exist to prove the real observation keep reading the host, and say so in one place
  that a reader and a filter can both see.

Non-Goals:

- Changing the product's fail-closed behaviour. A probe failure still refuses; that refusal is the
  product's answer to an unreadable host, and the tests that assert it keep doing so.
- Diagnosing why the probe fails under load (timeout, stderr on a partial listing, failed `fork`).
  Recorded in `beta-14/drafts/exit-preview-digest-stability-20261209.md`.
- Deleting the tests' own per-case stubs: a case that stubs a specific listing keeps its stub.

## Decisions

1. **The default is an empty table, bound where the other host bindings live.**
   `tests/conftest.py`'s `_hermetic_process_environment` gains one binding:
   `retirement.process_commands` and `apply.process_commands` return `""`. Two names, because
   `apply` imported the function directly; every other reader reaches it through the retirement
   module. No new fixture file, no parallel authority.
2. **The real table is one declared marker, `host_process_table`.** The autouse fixture returns
   without patching when the item carries the marker, so a marked test reaches the product's own
   call unchanged. The marker is registered in `.config/checks/pytest/pytest.toml`'s `markers` list:
   the configuration runs `strict = true`, so an unregistered mark is an error rather than a
   silently ignored intent. A test that stubs a specific listing does not need the marker.
3. **Marked per test, not per file, and only where the test proves the real observation.** The sweep
   below names them. A neighbour in the same file that asserts a completed cleanup stays unmarked
   and keeps the empty table.
4. **The marker list is proved by the sweep, not by reading.** Run the affected area with the empty
   table as the default and every failure reported: each test that fails is one that needs the host
   table. A test that passes under the empty table does not take the marker, and removing a marker
   makes its test fail again, which is the same evidence read backwards.

## Risks / Trade-offs

- A test that needs a *non-empty* host listing but was marked by mistake would pass locally and fail
  on a quieter or busier host. The sweep in decision 4 is the guard; the marker's declaration says
  what it is for.
- The empty table means a bug that only appears when the host lists something is not caught by the
  unmarked cases. The marked cases cover the observation itself; the composition (a listing that
  names a generation) is already covered by the existing per-case stubs.
- The marker adds a second class of test in this area. Its cost is one keyword and one registered
  name; the alternative — every affected case stubbing its own table — repeats three lines in a
  dozen files and lets the next case forget them.

## Migration Plan

None: tests only, no data or interface moves. A case that a later Change adds in this area inherits
the empty table and needs no annotation; one that proves the host observation adds the marker.
