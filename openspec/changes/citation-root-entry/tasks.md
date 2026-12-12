# Tasks

## 1. Admit the citation file

- [ ] 1.1 Add `CITATION.cff` to the root catalog's entry documents in
      `src/ethos/contracts/paradigm/paradigm.toml`. Done when a conforming tree that tracks it
      reports no `repository_paradigm_root_catalog` gap, and the same tree without it reports no
      `repository_paradigm_entry_documents` gap either.
- [ ] 1.2 Add the test in `tests/unit/repository/test_paradigm_report.py`: the citation file is
      admitted at the root and is not required. Done when the test fails with the catalog entry
      removed and passes with it present.
- [ ] 1.3 State the requirement's scenario in the `repository-paradigm` delta. Done when
      `openspec validate --strict` passes on the Change.
- [ ] 1.4 Record the addition under Unreleased in `CHANGELOG.md`. Done when the Added line names
      `CITATION.cff` and the formatting check passes.

## 2. Acceptance

- [ ] 2.1 Pass the whole proof at the Change's head in one host ticket. Done when
      `ethos prove --full --execute` reports `pass proven` with no required gap on that head.
