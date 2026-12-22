# Tasks

## 1. Contract and guidance

- [x] 1.1 Add `## CLI Surface` to `docs/governance/product-design-contract.md` after
      `## Screen Surface`, add `"cli-surface"` to `required_anchors` in
      `src/ethos/contracts/paradigm/paradigm.toml`, and name the new tuple in
      `tests/unit/contracts/test_repository_paradigm.py`.
      Evidence: the design-integrity report names no `design_canonical_owner_anchor_missing` gap
      and the paradigm contract test passes.
- [x] 1.2 Add the `CLI Surface` paragraph, with the per-language reference implementations as
      recommendations, to `src/ethos/resources/skills/ethos-repository-work/SKILL.md`; record the
      section, anchor and guidance under `CHANGELOG.md` `[Unreleased]`.
      Evidence: the skill names `CLI Surface` and each language row; one bullet under
      `## [Unreleased]`.

## 2. Verification

- [ ] 2.1 The repository's fast checks and the changed tests pass on the lane head.
      Evidence: `ethos lane check-chain` and the focused tests pass; OpenSpec validates the
      Change with its `skip_specs` marker.
- [ ] 2.2 An independent review of the whole change is answered in code or in this design.
      Evidence: review comment and triage beside the record.

## Workflow follow-up

- The full proof passes on the archived head (`ethos prove --full --execute`); the proof record
  stays with the lane's proof evidence.
- Land and publish once `v0.2.0-beta.18` has landed and the release lane frees the repository;
  retire the lane.
