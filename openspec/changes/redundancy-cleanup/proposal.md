# Proposal

## Why

T-22 (owner words of 2026-11-26 23:42) and DR-0047 leave the product-wide redundancy cleanup owed:
the product ceiling moved to 95,000 line-equivalents with 「清理仍欠」 recorded against it.
Two read-only measurements at dev `2dca279f2` name the removals: the mechanical scans of
2026-12-20 (duplicate bodies, unreferenced definitions, repeated literals) and the 2026-12-21
OCR rerun of the 170 files the 2026-12-17 review left unreviewed. This Change lands every
verified removal that changes no record, refusal or verdict, so the cleanup debt is closed
against a measured result.

## What Changes

- `src/ethos/repository/policy/boundary/catalog.py`: `DISTRIBUTION_MANIFEST_FILES` becomes an
  alias of `PACKAGE_METADATA_FILES` instead of a second copy of the same tuple; the boundary
  report keeps both keys.
- `src/ethos/adapters/store/custody.py` and `src/ethos/repository/paradigm/orchestration.py`:
  replace the two local `[0-9a-f]{64}` patterns with the existing `is_sha256_hex` from
  `ethos.contracts.digest`, which accepts the same strings.
- `src/ethos/adapters/mutation/lane_lifecycle/handoff/package.py`: `_artifact` hashes through
  `ethos.contracts.digest.file_sha256` instead of reading the whole file into `hashlib`.
- `src/ethos/adapters/mutation/branch_roles.py`: `_declared_renames` calls
  `legacy_role_names` from `ethos.adapters.admission.role_rename` instead of repeating its loop.
- Tests: delete four module-level constants no test reads
  (`tests/unit/adapters/repo/hook/test_admission.py`,
  `tests/unit/repository/test_paradigm_retained_origins.py`), one overwritten assignment
  (`tests/unit/mutation/test_git_effect_operations.py`), and two monkeypatches the tested path
  never calls (`tests/unit/lanes/handoff/test_package_failure_surfaces.py`,
  `tests/unit/kernel/test_handoff_contract.py`).
- No record, refusal reason, verdict or report key changes; nothing is added to the product's
  rule set (DR-0029 permits a narrowing in the freeze).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes, and `.openspec.yaml` sets `skip_specs: true`.

## Impact

- Product code: `repository/policy/boundary/catalog.py`, `adapters/store/custody.py`,
  `repository/paradigm/orchestration.py`, `adapters/mutation/lane_lifecycle/handoff/package.py`,
  `adapters/mutation/branch_roles.py`.
- Tests: `tests/unit/adapters/repo/hook/test_admission.py`,
  `tests/unit/repository/test_paradigm_retained_origins.py`,
  `tests/unit/mutation/test_git_effect_operations.py`,
  `tests/unit/lanes/handoff/test_package_failure_surfaces.py`,
  `tests/unit/kernel/test_handoff_contract.py`.
- Out of scope: `RetirementOperation.tree` (`src/ethos/contracts/retirement.py`), a written field
  whose removal changes the persisted contract and waits for the 0.2.0 tag; the OCR review's
  defect findings, which change a verdict or add a refusal; and moving tests onto shared builders.
