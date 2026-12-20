# Tasks

## 1. Declaration and repair

- [x] 1.1 Refresh the lane onto the landed `screen-surface` base, re-run the paradigm report, and
      write `.ethos/profile.toml` `[screen] modules` as the exact tracked files it names; the
      report then lists no `screen_output` or `structured_logging` gap for a declared file except
      the compact JSON still repaired in 1.2. Evidence: the paradigm report in the lane lists no
      `repository_paradigm_screen_output:` or `repository_paradigm_structured_logging:` gap.
- [x] 1.2 Indent the five `tools/ci` prints (`dependency_audit.py` lines 262 and 348, `mcp.py`
      line 491, `ci_projection.py` lines 96 and 131) with `indent=2`, and the seven Node
      `JSON.stringify` stdout sites (`analysis.mjs`, `selection.mjs`, `prettier-ignored.mjs`,
      `archive.mjs` lines 241 and 270, `configuration.mjs` line 200, `relocation.mjs` line 201)
      with `null, 2`; their tests pass.
      Evidence: the focused Python and `tests/architecture/product-helpers.test.mjs` tests pass;
      `configuration.mjs` line 192 stays unchanged.
- [x] 1.3 Record the declaration and the indented prints under `CHANGELOG.md` `[Unreleased]`.
      Evidence: one bullet under `## [Unreleased]`.

## 2. Verification

- [x] 2.1 The repository's fast checks and the changed tests pass on the lane head. Evidence:
      `ethos lane check-chain` and the focused tests pass; the paradigm report names no screen
      gap for ETHOS.
      Evidence: check-chain cc-ss-ethos-2 passed on f05ac9054 (precheck 0 findings, 2732 passed,
      1 skipped; readiness 28 gates passing, 6 not_run); the focused Node (9) and Python (125)
      tests passed; the paradigm scan names no screen gap.
- [x] 2.2 An independent review of the whole change is answered in code or in this design.
      Evidence: model review 10b752edb..f05ac9054, 10 paths read (complete), no comment; triage
      beside the record.

## Workflow follow-up

- The full proof passes on the archived head (`ethos prove --full --execute`); the proof record
  stays with the lane's proof evidence.
- Land, publish and retire the lane.
