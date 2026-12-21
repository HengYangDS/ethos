# Tasks

## 1. Product removals

- [x] 1.1 `repository/policy/boundary/catalog.py`: make `DISTRIBUTION_MANIFEST_FILES` an alias of `PACKAGE_METADATA_FILES`; verify `pytest tests/unit/policy/test_product_boundary_remaining_public.py tests/architecture/test_product_boundaries.py -q` passes.
- [x] 1.2 `adapters/store/custody.py` and `repository/paradigm/orchestration.py`: replace the local `[0-9a-f]{64}` patterns with `is_sha256_hex` from `ethos.contracts.digest`; verify `pytest tests/unit/adapters/store/test_custody.py tests/unit/repository/test_paradigm_orchestration.py -q` passes.
- [x] 1.3 `adapters/mutation/lane_lifecycle/handoff/package.py`: `_artifact` hashes with `file_sha256`; verify `pytest tests/unit/lanes/handoff -q -k package` passes.
- [x] 1.4 `adapters/mutation/branch_roles.py`: `_declared_renames` calls `legacy_role_names`; verify `pytest tests/unit/contracts/test_branch_roles.py tests/unit/mutation -q -k branch_role` passes.

## 2. Test removals

- [x] 2.1 Delete `_FORMAT_POLICY`, `_SECRET_POLICY`, `_SECRET_IGNORE` in `tests/unit/adapters/repo/hook/test_admission.py` and `_NAMES` in `tests/unit/repository/test_paradigm_retained_origins.py`; verify `pytest tests/unit/adapters/repo/hook/test_admission.py tests/unit/repository/test_paradigm_retained_origins.py -q` passes.
- [x] 2.2 Delete the overwritten `head = git(repo, "rev-parse", "HEAD")` before the source commit in `tests/unit/mutation/test_git_effect_operations.py`; verify `pytest tests/unit/mutation/test_git_effect_operations.py -q` passes.
- [x] 2.3 Delete the dead monkeypatches in `tests/unit/lanes/handoff/test_package_failure_surfaces.py` (`verified_handoff_manifest` when `manifest=` is passed) and `tests/unit/kernel/test_handoff_contract.py` (`validate_schema_instance` before the symlink check returns); verify both test files pass.

## 3. Verification

- [x] 3.1 Run the targeted test files above, measure the source budget with `source_budget_report`, and record the before/after counts in the Change's archive input. Measured at 2dca279f2 → 920c06fdf: enforced python_product 90,700 → 90,695, python_tests 127,589 → 127,576; targeted tests 227 passed in one run (2026-12-21).
- [x] 3.2 Obtain the independent OCR review of the diff and answer every finding in code or in this design. Done: `ocr review --from 2dca279f2 --to 8696ffa87` completed over 10 files with 0 comments (`$D/redundancy-review.json`, 344,874 tokens).

## Workflow follow-up

- Archive the Change after the full proof on the archived head passes.
- Land and publish dev and main to both forges.
