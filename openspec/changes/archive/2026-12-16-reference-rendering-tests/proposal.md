# Reference Rendering Tests

## Why

`src/ethos/surface/cli/reference.py` renders `docs/reference/commands.md`, and the only test that
calls `render()` does so in a fresh subprocess, so the coverage rule reports the module's own lines
as unrun by its direct tests. The precheck of `docs-reference-projection` failed on exactly that:
nine lines (40–46, 51, 55) at 55 percent.

## What Changes

- Add `tests/unit/cli/test_command_reference_rendering.py`: direct tests that call `render()` in
  this process, write through `main()`, and run the module's `__main__` entry through `runpy`.
- No product change: the writer still writes just `docs/reference/commands.md`, and its page is
  unchanged.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The behaviour under test is already required by the command reference's own requirement, so
`skip_specs: true` in this change's `.openspec.yaml` declares the opt-out and no delta is written.

## Impact

- `tests/unit/cli/`: one new file, three tests.
- The coverage finding against `reference.py` clears, so the `docs-reference-projection` lane can
  pass its precheck and proof.
