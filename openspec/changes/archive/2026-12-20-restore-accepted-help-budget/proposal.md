# Proposal

## Why

The full proof at `5f0424482` blocked in the `unit-architecture` gate on
`tests/unit/cli/test_catalog_commands.py::test_help_prints_the_catalog_as_text_and_as_one_bounded_result`.
`ethos lane --help --json` now prints 50,397 bytes of full lane command declarations, above the
declared `help` payload budget of 48 KiB, so the result is bounded and carries a top-level `bound`
key. The lane group already lists its nested groups by name to stay in budget, but its direct
commands alone crossed the line when `lane restore-accepted` was added.

## What Changes

- Raise the declared `help` payload budget from 48 KiB to 64 KiB, the next 16 KiB step above the
  measured lane help result of 50,397 bytes, and update the measurement note beside it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The command-plane specification names the declared budget without a number; the declaration
stays in `src/ethos/result.py`.

## Impact

- `src/ethos/result.py`: the `help` entry of `PAYLOAD_BUDGETS` and its measurement comment.
- `CHANGELOG.md`: one `### Fixed` entry under `[Unreleased]`.
- No change to the help content, the command catalog or any verification result.
