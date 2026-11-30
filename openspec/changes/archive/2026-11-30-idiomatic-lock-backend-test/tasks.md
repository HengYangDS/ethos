# Tasks

## 1. The test

- [x] 1.1 Rewrite `test_native_idiomatic_declaration_survives_locked_input_isolation` in
      `tests/unit/adapters/toolchain/test_mise.py` for two tools with backends of mise's own,
      `node` from `package.json` and `python` from `.python-version`: no package manager in the
      declaration, no lock entry of the case's own, no alias. Done when the module passes at the
      lane's head with mise 2026.11.15 selected; each mutant of the fixture or of the product that
      the test's sentences name fails it in a scratch copy; Ruff, the format check and Ty accept
      it; and the file stays within 500 effective lines.
      Read 2026-11-30 at 26e3a2971: the module passes, 49 of 49, with mise 2026.11.15 selected; six
      mutants of the product and eight of the fixture each fail the case in a scratch copy; the
      static pre-check (Ruff, its format check and Ty over the tree) reports 0 findings; and the
      file has 465 effective lines.
