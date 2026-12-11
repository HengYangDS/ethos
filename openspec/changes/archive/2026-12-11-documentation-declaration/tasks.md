# Tasks

## 1. Declaration

- [x] 1.1 Extend `DocumentConventions` with the role homes, the required documents, the design owner
      and its anchors, and the projections with their anchor, and add their values to
      `paradigm.toml`'s `[documents]` table; add the `size.index_nonblank_lines` parameter row. Done
      when `tests/unit/contracts/test_repository_paradigm.py` shows the loaded values equal the
      constants they replace and the size defaults include the new row. Done: `79c3cca8a`; the
      loaded values equal the five constants, and the test file passes.
- [x] 1.2 Declare `metadata_fields`, `states`, `roles` and `reserved_states` in `[documents]` and
      in the model. Done when `tests/unit/contracts/test_repository_paradigm.py` shows the loaded
      values equal the constants they replace. Done: `1c9d6d457`; 4 fields, 6 states, 14 roles and 2
      reserved states equal the removed constants, and the test file passes.

## 2. Readers

- [x] 2.1 Read the required documents in `audit.py` and the design owner, its anchors and the
      projections in `integrity.py` from the paradigm, and remove the constants. Done when no module
      in `src/` or `tests/` names the removed constants and the audit and design-integrity tests
      pass. Done: `79c3cca8a`; no module names them, and the repository unit tests pass.
- [x] 2.2 Read the README index ceiling in `health.py` through `repository_resolution`, and remove
      `_INDEX_NONBLANK_LINES`. Done when `tests/unit/governance/test_docs_readme_index.py` passes
      and covers a repository that declares a lower `size.index_nonblank_lines`. Done:
      `79c3cca8a`; four cases pass, one of them a declared ceiling of 5.
- [x] 2.3 Run `openspec validate documentation-declaration --strict` and the documentation, audit
      and design-integrity gates on the lane head, and see each pass with the same verdicts as on
      its base. Done: `79c3cca8a`; the Change validates, and `repository-audit`,
      `markdown-lint`, `docs-registry`, `product-boundary`, `module-layout`, `repository-hygiene`,
      `source-budget`, `ruff` and `python-types` pass.
- [x] 2.4 Read the metadata fields and the state and role vocabularies in `registry.py`,
      `health.py` and `integrity.py` from the paradigm, and remove `REQUIRED_FIELDS`,
      `DEFAULT_STATE_VALUES`, `DEFAULT_ROLE_VALUES`, `DEFAULT_ALLOWED_STATES`,
      `DEFAULT_ALLOWED_ROLES` and `RESERVED_STATE_VALUES`. Done when no module in `src/` or `tests/`
      names them and `tests/unit/governance/test_docs_vocabulary.py` shows each reader following a
      changed declaration, including a reserved state that a taxonomy lists. Done: `1c9d6d457` and
      `b5a521ab4`; no module names them, and the vocabulary tests pass.

## 3. Review

- [x] 3.1 Have the whole change read by a reviewer that has not seen it, and answer each finding in
      code or in this design. Done: `08d708b25`; seven findings answered, in code or in the design's
      Review Record.
- 3.2 Moved to Workflow follow-up by the tasks rule of `openspec/config.yaml`: a Change keeps its
      own proof outside the snapshot it verifies.
- [x] 3.3 Have the vocabulary slice read by a reviewer that has not seen it, and answer each finding
      in code or in this design. Done: `b5a521ab4` answers six findings, and the commit that ticks
      this task answers a closing reader's five; both are in the design's Review Record.

## Workflow follow-up

- Prove the archived head with `ethos prove --execute --full --change documentation-declaration`
  and see `verdict` `pass` before the landing.
