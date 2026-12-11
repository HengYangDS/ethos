# Tasks

## 1. A proof result carries why an executed gate did not pass

- [x] 1.1 `summarize_checks` keeps `failure_output` for a check whose verdict is not `pass`, and
      no such field for a check that passed. Done when a unit test shows a check whose cause is
      only on stderr carrying those lines, and a passing check carrying none.
- [x] 1.2 `result._inline_step` reads `failure_output` when the check carries it, and keeps its
      present prefix rule otherwise. Done when a result over its budget keeps the check's own
      lines in `bound.failing`.

## 2. A receipt binds the index's staged listing

- [x] 2.1 The receipt's index node accepts a staged-listing digest or the earlier identity and
      file digest, and refuses any other shape. Done when a unit test accepts both stored shapes
      and a malformed one refuses.
- [x] 2.2 `_staged_rows` reads the listing from the index's own directory; snapshot, verification
      and removal apply the staged rule to a staged-listing receipt and the recorded binding to
      an earlier one. Done when a receipt derived by this build verifies after a rewrite, and one
      derived in the earlier shape still verifies by its identity.
- [x] 2.3 The removal loop re-admits the index at a `stat` per node and re-reads the listing only
      when the file moved. Done when no `git ls-files` runs while the index file is unchanged.

## 3. Regressions

- [x] 3.1 An abandonment whose index only had its stat cache rewritten applies and removes the
      reviewed worktree.
- [x] 3.2 An abandonment whose staged content changed refuses `retirement_content_drift` and
      removes nothing.
- [x] 3.3 A process holding the index open still refuses `retirement_content_in_use`.

## 4. Checks

- [x] 4.1 `openspec validate actionable-refusals --strict` passes.
- [x] 4.2 Ruff and the type gate pass on the changed files.
- [x] 4.3 The focused unit suites for proof reports, results and lane retirement pass.
- [x] 4.4 The architecture decision-density check passes with the changed files.
