# Tasks

## 1. Superseded payload-equal commits in a non-ancestral range

- [x] 1.1 Add the payload-identity computation and the superseded set for a non-ancestral
      range without a repair receipt in `src/ethos/adapters/repo/commit/integration.py`. Done
      when a rewritten range admits payload-equal commits and still refuses a corrected one.
      Evidence: `8204ec133`; `test_non_ancestral_rewritten_range_admits_conserved_payloads`
      and `test_non_ancestral_rewritten_range_judges_a_corrected_commit` pass.
- [x] 1.2 In `_validate_commit_revisions`, keep only signature policy and trust gaps for a
      superseded revision. Done when a superseded commit with an old subject passes and an
      unsigned superseded commit still fails. Evidence: `8204ec133`;
      `test_unsigned_superseded_commit_keeps_its_signature_gap` passes.
- [x] 1.3 Add tests: a rewritten non-ancestral range with conserved payloads passes; a
      corrected commit and a new commit are judged; an unreadable remote head keeps
      `commit_range_remote_unreadable`; a tag target follows the same rule. Done when the
      tests pass. Evidence: `test_history_repair_closure.py`, 16 passed.

## 2. Hosted CI fetches the missing remote head

- [x] 2.1 Add the fetch step to `.config/ci/pipeline.cue` and render `.github/workflows/ci.yml`
      and `.gitlab-ci.yml`. Done when the rendered files match the templates and the
      projection tests pass. Evidence: `8204ec133`; `test_ci_provider_projections.py` passes.

## 3. Spec delta and checks

- [x] 3.1 Place the spec delta from 契约文档 under
      `openspec/changes/commit-range-superseded-history/specs/repository-governance/spec.md`.
      Done when `openspec validate --strict` passes. Evidence: `openspec validate --strict`
      reports `Change 'commit-range-superseded-history' is valid`.
- [x] 3.2 Pass the full precheck at the committed head. Done when the precheck passes with no
      finding. Evidence: crsh-pc1 at `436a2bd9c` (tree `1be5d3eff55e`), 148 of 582 test files,
      2777 passed, 0 findings.

## Workflow follow-up

- Archive, prove, publish, land and retire with the lane that carries this Change.
