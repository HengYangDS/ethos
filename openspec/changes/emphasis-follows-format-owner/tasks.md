# Tasks

## 1. Require one emphasis style per OpenSpec document

- [x] 1.1 Change `MD049` to `consistent` in the `openspec/**` override and state in the
      header comment that the emphasis marker follows the file's format owner; verify by
      running `src/ethos/adapters/gates/markdown.mjs` with this config over an `openspec`
      file that uses underscores (passes) and one that mixes both markers (fails with
      MD049).
- [x] 1.2 Add the regression to `tests/unit/adapters/gates/test_markdown_lint.py`: an
      all-underscore OpenSpec document passes the shipped floor, a mixed one is refused,
      and an all-asterisk one still passes; verify with
      `.venv/bin/python -m pytest -c .config/checks/pytest/pytest.toml`
      `tests/unit/adapters/gates/test_markdown_lint.py` (5 passed).

## 2. Verify the gate on the real tree

- [x] 2.1 The Markdown gate over ETHOS's own documents reports no new finding. A lone
      `ethos prove --gate markdown-lint` refuses on `quality_obligation_unproven:behavior`
      and `:static-analysis` and names the full proof as its next action; the evidence is
      the full precheck's static segment, which passed with 0 findings on trees
      `d42a0077a` and `6d508afa`, and the full proof runs the gate itself as the landing
      precondition.
