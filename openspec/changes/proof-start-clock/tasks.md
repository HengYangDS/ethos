## 1. Bind the cases to the file's clock

- [x] 1.1 `test_a_preview_notes_residue_and_names_its_removal` and
      `test_without_a_residue_gate_the_policy_is_not_applied` in
      `tests/unit/application/test_proof_start.py` pass `now=_NOW`; at a real time whose horizon
      passes the Lease end, the file passes (20 passed) where the unfixed file failed the second
      case (2026-12-13T23:12Z).

## 2. Prove the Change

- [x] 2.1 The lane's pre-check and readiness pass on the lane head: psc-pc2, 359 passed (07:27);
      readiness psc-rd1, 28 gates passed.

## Workflow follow-up

- Run the full proof at the archived head in one host ticket and land through the kit's chain; then
  tell the docs session (`ETHOS 文档底座`) that dev has the fix.
