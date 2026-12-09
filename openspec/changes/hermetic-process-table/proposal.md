## Why

The unit suite reads the host's real process table, so its verdict depends on what else the machine
is running. `process_commands` (`src/ethos/adapters/repo/runtime/retirement.py:64-77`) runs `ps` and
refuses `hook_runtime_consumers_unknown` on any non-zero exit or any stderr; retirement then keeps
every generation and reports `deferred`. Tests that assert a completed cleanup inherit that
refusal. Two full prechecks failed this way on a busy host — 15 red of 6,983 on 2026-12-09 22:37,
and one red of 6,998 on 2026-12-10 01:01 — while the same cases pass when the host is quiet; one
of them fails identically within 6 s when the probe is forced to refuse (2026-12-10 01:11).

## What Changes

- The suite gets a test-owned default for that observation: an empty process table, bound by an
  autouse fixture, so a test's verdict no longer depends on the host's processes.
- The cases that exist to exercise the real listing opt in with one registered marker,
  `host_process_table`, and keep reading the host through the product's own call.
- No product code, declared parameter or contract changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: the observable behaviour under test is unchanged, so the Change carries no spec delta.

## Impact

`tests/conftest.py` (the autouse binding and the marker's registration),
`.config/checks/pytest/pytest.toml` (the marker's declaration), and the test files the marker sweep
names — 12 files under `tests/unit/adapters/repo/hook`, `tests/unit/adapters/repo/runtime`,
`tests/unit/adapters/store/retention` and `tests/unit/adoption` read the host table under a refused
probe (JUnit record `tests-probe-sweep.junit.xml`, 2026-12-10 01:26).
`tests/unit/adoption/quality/native/test_nox.py` is excluded from that count: its failures came
from the probe plugin's import path leaking into the Nox subprocess, not from the table.
Out of scope: why the host probe itself refuses under load (a timeout, stderr on a partial `ps`
listing, or a failed `fork` — the gap name hides the raised error by design); that product
question is recorded in `beta-14/drafts/exit-preview-digest-stability-20261209.md` and is not
changed here.
