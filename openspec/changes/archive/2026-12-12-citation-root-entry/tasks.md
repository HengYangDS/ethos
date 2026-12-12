# Tasks

## 1. Admit the citation file

- [x] 1.1 Add `CITATION.cff` to the root catalog's entry documents in
      `src/ethos/contracts/paradigm/paradigm.toml`. Done when a conforming tree that tracks it
      reports no gap for it and `paradigm_path_gaps("CITATION.cff")` is empty.
- [x] 1.2 Add the test in `tests/unit/repository/test_paradigm_report.py`: the citation file is
      admitted at the root for the report and prewrite, and a tree without it reports no gap for
      it. Done when the test fails with the catalog entry removed and passes with it present.
- [x] 1.3 Record the addition under Unreleased in `CHANGELOG.md`. Done when the Added line names
      `CITATION.cff` and the formatting check passes.

## Workflow follow-up

- Run the full proof at the archived head in one host ticket as the Change's acceptance.
