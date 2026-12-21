# Proposal

## Why

T-22 (owner words of 2026-11-26 23:42) and DR-0047 leave the product-wide redundancy cleanup owed:
the product ceiling moved to 95,000 line-equivalents with 「清理仍欠」 recorded against it. The
read-only scans of 2026-12-20 at dev `7c1c5d992` found only about four deletable product lines and
four test lines in the mechanical categories (exact duplicate bodies, unreferenced definitions,
repeated literals); this Change removes the redundancy that is measured, so the cleanup debt is
closed against a measured result rather than carried by memory.

## What Changes

- `src/ethos/repository/policy/boundary/catalog.py`: `DISTRIBUTION_MANIFEST_FILES` becomes an
  alias of `PACKAGE_METADATA_FILES` instead of a second copy of the same tuple; the boundary
  report keeps both keys.
- `tests/unit/adapters/repo/hook/test_admission.py` and
  `tests/unit/repository/test_paradigm_retained_origins.py`: delete the four module-level
  constants no test reads (`_FORMAT_POLICY`, `_SECRET_POLICY`, `_SECRET_IGNORE`, `_NAMES`).
- `src/ethos/adapters/store/custody.py` and `src/ethos/repository/paradigm/orchestration.py`:
  replace the two local `[0-9a-f]{64}` patterns with the existing `is_sha256_hex` from
  `ethos.contracts.digest`, which checks the same set.
- No record, refusal reason, verdict or report key changes; nothing is added to the product's
  rule set (DR-0029 permits a narrowing in the freeze).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes, and `.openspec.yaml` sets `skip_specs: true`.

## Impact

- `src/ethos/repository/policy/boundary/catalog.py`: one alias in place of a duplicated tuple.
- `src/ethos/adapters/store/custody.py`, `src/ethos/repository/paradigm/orchestration.py`: the
  digest check calls the shared contract helper.
- `tests/unit/adapters/repo/hook/test_admission.py`,
  `tests/unit/repository/test_paradigm_retained_origins.py`: four unused constants removed.
- Out of scope: `RetirementOperation.tree` (`src/ethos/contracts/retirement.py`), a written field
  whose removal changes the persisted contract and waits for the 0.2.0 tag; and every change that
  adds a refusal or changes acceptance.
