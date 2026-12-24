# Proposal

## Why

Two governed repositories reported refusals on 2026-12-24 that were right and hid what mattered:

- `ethos prove --gate <id> --execute` is refused before its gates while the repository holds another
  gap, and the result does not say that the gate never ran. One session read it as a pass of its
  static gate; the gate's one real failure showed only when the full proof was prepared.
- `ethos lane prewrite` refused `CHANGELOG.md` as uncovered. The cause was a heading missing from
  the selected Change's design, which only `ethos status` named.
- Seven codes that stopped the second repository's session state no repair, and the registry holds
  neither `editor_root_missing` nor `editor_root_mismatch`.

## What Changes

- A proof that is refused before its first gate names the selected gates as not run, in
  `data.not_run` and on a `not run:` line of the human output.
- While a missing template heading is what closes a Change's paths, prewrite names that heading
  beside every path that it refuses, not only beside a path inside the Change.
- The registry states a repair for `lease_binding_missing`, `lease_rebind_ref_not_own_session`,
  `openspec_change_incomplete`, `openspec_change_path_mismatch`, `openspec_material_path_uncovered`,
  `prewrite_patch_invalid` and `write_admission_not_armed`, and gains the two editor root codes with
  theirs.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `command-plane`: a proof refused before its gates names the gates that it did not run.
- `repository-governance`: a path refused for template drift names the drift.

## Impact

`src/ethos/application/proof/`, `src/ethos/surface/cli/output.py`,
`src/ethos/adapters/admission/prewrite_decision.py`,
`src/ethos/adapters/openspec/lifecycle/scope.py`, `src/ethos/contracts/codes/gaps.toml`, their tests
and `CHANGELOG.md`. No verdict, exit status or next action changes; a refusal can list one more gap.
The first case of the open Change `focused-proof-result` is delivered here.
