# Tasks

## 1. Declaration

- [ ] 1.1 Extend `DocumentConventions` with the role homes, the required documents, the design owner
      and its anchors, and the projections with their anchor, and add their values to
      `paradigm.toml`'s `[documents]` table; add the `size.index_nonblank_lines` parameter row. Done
      when `tests/unit/contracts/test_repository_paradigm.py` shows the loaded values equal the
      constants they replace and the size defaults include the new row.

## 2. Readers

- [ ] 2.1 Read the required documents in `audit.py` and the design owner, its anchors and the
      projections in `integrity.py` from the paradigm, and remove the constants. Done when no module
      in `src/` or `tests/` names the removed constants and the audit and design-integrity tests
      pass.
- [ ] 2.2 Read the README index ceiling in `health.py` through `repository_resolution`, and remove
      `_INDEX_NONBLANK_LINES`. Done when `tests/unit/governance/test_docs_readme_index.py` passes
      and covers a repository that declares a lower `size.index_nonblank_lines`.
- [ ] 2.3 Run `openspec validate documentation-declaration --strict` and the documentation, audit
      and design-integrity gates on the lane head, and see each pass with the same verdicts as on
      its base.

## 3. Review and proof

- [ ] 3.1 Have the whole change read by a reviewer that has not seen it, and answer each finding in
      code or in this design.
- [ ] 3.2 Prove the lane head with `ethos prove --execute --full --json` and see `verdict` `pass`.
