# Tasks

## 1. The test

- [x] 1.1 Rewrite the over-long MODIFIED requirement case of
      `tests/unit/cli/test_openspec_archive_transition.py` to the outcome under OpenSpec 2.2.0.
      Done when the module passes at the lane's head; each mutant of the product or of the fixture
      that the test's sentences name fails it in a scratch copy; Ruff, the format check and Ty
      accept it; and the file stays within 500 effective lines.
      Read 2026-11-30 at 096bf0622: the module passes, 14 of 14; four mutants, of the fixture and
      of the product, each fail the case in a scratch copy; the static pre-check (Ruff, its
      format check and Ty over the tree) reports 0 findings; and the file has 447 effective lines.
