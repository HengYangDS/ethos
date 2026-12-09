# Proposal

## Why

When an installed release's runtime image holds Python bytecode, `ethos hook install --runtime`
refuses with `hook_install_failed:hook_runtime_payload_mismatch` and names neither the files nor
the repair (known defect `installed-image-bytecode-refuses-hook-install`). A refusal that names
the differing paths and, for bytecode, the repair, lets the operator fix the image without reading
ETHOS's source.

## What Changes

- A runtime payload mismatch keeps its gap `hook_runtime_payload_mismatch` and now carries an
  observation: the runtime, and the paths found unexpected, missing or changed, each list sorted
  and cut at 20 paths beside its full count.
- A difference made only of Python bytecode carries a next action that deletes the listed bytecode
  below the runtime.
- `ethos hook install` reports that observation as its `contract_observation`, and the refusal's
  own next action when it has one, in place of `ethos status`.
- The defect entry `installed-image-bytecode-refuses-hook-install` stays open, since one run of
  the image's interpreter without `-B` still makes the install fail; its body says what the
  refusal now names.

Not breaking: no gap code, verdict or existing field changes; the observation is new data.

Out of scope: shipping bytecode-free or deterministic bytecode images, and carrying the
observation through paths that read only the gap's text (`ethos status`, a selection that follows
the accepted pin).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `runtime-activation`: a runtime payload mismatch names the paths that differ.

## Impact

- `src/ethos/adapters/repo/runtime/manifest.py`, `selection.py` and `materialization/effect.py`:
  one payload check that names the differences.
- `src/ethos/application/hook/installation.py`: the install result carries them.
- Tests of the manifest, selection, materialization and hook install; the defect entry and one
  changelog line.
