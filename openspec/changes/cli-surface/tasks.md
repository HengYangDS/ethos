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

- [x] 2.1 The repository's fast checks and the changed tests pass on the lane head.
      Evidence: static precheck 0 findings on tree 20a459b3d3f25b7da6c4d66ec1e29011a38f03ee (head
      fa1ab4746); the two changed-area test files pass, 96 passed in 1.70 s; the 63-file impacted
      run refused at the host load gate (38.65 against 16) and runs after the lane refresh;
      OpenSpec validates the Change with its `skip_specs` marker.
- [x] 2.2 An independent review of the whole change is answered in code or in this design.
      Evidence: OCR review 1d9326c15..2369ed0e5 gave 0 comments on its 2 supported files
      (`build/runtime/work/ux-conformance/cli-surface-review.json`); a fresh read-only reviewer
      read 1d9326c15..878656d82 and named 9 findings, all answered in fa1ab4746 (contract `--json`
      refusal, usage-error text, anchor count, changelog anchor, quoted sentence, configured
      libraries, version source, unknown command, wording counts).

## Workflow follow-up

- The full proof passes on the archived head (`ethos prove --full --execute`); the proof record
  stays with the lane's proof evidence.
- Land and publish once `v0.2.0-beta.18` has landed and the release lane frees the repository;
  retire the lane.
