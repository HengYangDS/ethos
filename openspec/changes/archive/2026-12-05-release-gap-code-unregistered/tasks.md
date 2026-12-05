# Tasks

## 1. Remove the row

- [x] 1.1 Delete `release_effect_evidence_missing` from
      `src/ethos/contracts/codes/gaps.toml`. Done when
      `pytest tests/architecture/test_gap_registry.py` passes.

## 2. Verify

- [x] 2.1 The whole architecture suite passes locally, so no second failure stays masked behind
      the one this Change fixes.
- [x] 2.2 `openspec validate release-gap-code-unregistered --strict` passes.
