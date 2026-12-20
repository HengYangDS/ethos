# Tasks

## 1. Standard

- [x] 1.1 State the screen and log standard as `## Screen Surface` in
      `docs/governance/product-design-contract.md` and add its anchor `screen-surface` to
      `documents.design_owner.required_anchors`; the design-integrity check passes and names the
      section. Evidence: `tests/architecture/test_product_design_contract.py` and
      `tests/unit/contracts/test_repository_paradigm.py` pass.
- [x] 1.2 Name in the guidance's status step (`ethos-repository-work` skill) where a reported
      `screen-output` or `structured-logging` gap is repaired, citing the contract section and
      aigw-cli `internal/terminal`. Evidence: status step sentence in `SKILL.md`.

## 2. Declaration and obligations

- [x] 2.1 Add the optional `[screen] modules` section to the repository profile model in
      `profile.py`; a profile naming a list loads, a wrong type is refused, and profile tests pass.
      Evidence: `test_a_malformed_screen_section_is_refused`; `tests/unit/adoption/profile` passed.
- [x] 2.2 Declare `screen-output` and `structured-logging` as reporting and give the Python, Go,
      JavaScript, TypeScript, JSX, TSX and Rust language rows their `screen_stdout`,
      `screen_stderr` and `compact_json` forms in `paradigm.toml`; the declaration loads.
      Evidence: `test_the_screen_obligations_report_and_do_not_block` passes.
- [x] 2.3 Report both obligations from `src/ethos/repository/paradigm/screen_output.py`, wired
      into the paradigm report; focused tests cover each scenario of the delta and pass.
      Evidence: `tests/unit/repository/screen_surface/` 100 passed;
      `tests/unit/contracts/test_repository_paradigm.py` 63 passed.
- [x] 2.4 Measure the paradigm report on ETHOS before and after; record the obligation's share
      here. Evidence: median of 3 runs on 4,135 tracked paths, 3.75 s before and 4.42 s after;
      `screen_output_gaps` alone 0.71 s (about 19% of the after report).

## 3. ETHOS declaration (follow-up)

ETHOS's own `[screen] modules` in `.ethos/profile.toml` and the compact-JSON repair of the two
`tools/ci` scripts and six Node gate helpers are delivered by the next Change
`screen-surface-ethos`. The installed hook runtime reads `.ethos/profile.toml` with the accepted
dev profile model and refused `[screen]` as `extra_forbidden:screen` until this Change's model is
the accepted runtime. Measured on the lane with the profile read as empty: 29 gaps over 25 files;
after the declaration and the repairs: none.

## 4. Verification

- [x] 4.1 An independent review of the whole change is answered in code or in this design.
      Evidence: model review chain 36865301a..33b2e9b71, seven rounds, the last with no comment.
- [x] 4.2 The repository's fast checks and the changed tests pass on the lane head.
      Evidence: arch-tests 45 files passed; the screen-surface, paradigm contract and decision
      density tests 165 passed; ruff check and format pass.
