# Tasks: answering the lane's model-review findings

## 1. Close the refusal gaps

- [x] 1.1 `record_binding` refuses with `lease_generation_stale:<lane_ref>` when a mint that
      carries a binding names no stored `leases` row; a case drops that row, calls it, and
      asserts the refusal; `pytest tests/unit/lanes/lease/test_lease_storage.py` passes.
- [x] 1.2 `reacquire_lease` maps a `minted_binding` failure to `lease_identity_unavailable:<branch>`
      with `identity_unreadable_diagnostic`; a `test_reacquisition.py` case stubs the reader to
      raise and asserts the gap, and the file passes.
- [x] 1.3 `CurrentAuthority` carries `all_gaps`, and `gaps` returns every one of them; a case in
      `test_public_projection.py` with a foreign holder and generation 0 asserts both gaps, and
      the file passes.
- [x] 1.4 `archive_preflight_report` requires `root` and `actor`; its two test calls pass them,
      `pytest tests/unit/cli/test_lane_lifecycle_public_projection.py` passes, and ruff reports no
      unused default.
- [x] 1.5 The retirement's identity step keeps the `isinstance` guard on `authority["lease"]`;
      `pytest tests/unit/lanes/retirement` passes.

## 2. Pin what the tests claim

- [x] 2.1 `test_effect_boundaries.py` asserts each injected key's presence matches its expected
      value, so a regression emitting the keys as `None` fails; the file passes.
- [x] 2.2 `test_abandonment_admission.py` drops the `expired` branches its parametrisation can no
      longer reach; the file passes and the expired paths stay covered by their own tests.
- [x] 2.3 `tests/support/lifecycle_cases.py` gains `expire_lease`, and
      `test_public_projection.py` calls it instead of writing both storage rows by hand; the file
      passes.
- [x] 2.4 `test_reacquisition.py` pins that a reacquire whose session id matches but whose control
      pid and start time differ is recognised; the file passes.

## 3. Verify the whole batch

- [x] 3.1 The four lease test files pass together: `test_lease_storage.py`,
      `test_takeover_binding_boundaries.py`, `test_rebind.py`, `test_reacquisition.py`.
- [x] 3.2 `pytest tests/architecture/test_parallel_implementations.py` passes.
- [x] 3.3 The repository's ruff check and format check pass on every touched file with
      `.config/checks/ruff/ruff.toml`, and the Markdown checks pass on the Change's own documents.

## Workflow follow-up

- Write the review record's triage, with one verdict per comment.
- Archive this Change, run the incremental precheck, prove the archived head, and land the lane.
