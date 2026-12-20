## ADDED Requirements

### Requirement: Tests state positive contracts

The paradigm report SHALL name, as one gap per file, each tracked test file in which a negated
assertion names a quoted value that no other line of that file holds and that no tracked file
outside the tests and the history holds. The gap's repair SHALL name each such line and value. The
obligation SHALL be a reporting obligation: its gaps SHALL NOT block, and `pre-commit` SHALL admit
a staged test file that has one.

#### Scenario: A test denies a retired file

- **WHEN** `tests/test_layout.py` holds `assert not (ROOT / "tools/old.py").exists()` and no other
  tracked file outside the tests and the history names `tools/old.py`
- **THEN** the paradigm reports `repository_paradigm_positive_contract:tests/test_layout.py` among
  its reported gaps and not among its required gaps, and its repair names the line and
  `tools/old.py`.

#### Scenario: A test checks a value that the product still states

- **WHEN** a test asserts `"--offline" not in command` and a tracked source file holds `--offline`
- **THEN** the paradigm reports no positive-contract gap for that test.

#### Scenario: A test denies a value that it created

- **WHEN** a test writes `docs/draft.md` into a fixture and later asserts `"docs/draft.md" not in
report`
- **THEN** the paradigm reports no positive-contract gap for that test.

#### Scenario: A retired value survives only in the history

- **WHEN** a test asserts `"registry" not in gates` and `registry` appears only in the changelog and
  in a decision record
- **THEN** the paradigm reports the test's file as a positive-contract gap.

#### Scenario: A denied value is spelled from joined literals

- **WHEN** a test holds `assert not hasattr(module, "set_" + "mode")` and no other tracked file
  outside the tests and the history holds `set_mode`
- **THEN** the paradigm reports the test's file as a positive-contract gap, and its repair names
  `set_mode`.

#### Scenario: A Go test fails when output holds a retired word

- **WHEN** `cmd/app/main_test.go` holds `if strings.Contains(out, "legacy mode") {` and no other
  tracked file outside the tests and the history holds `legacy mode`
- **THEN** the paradigm reports `repository_paradigm_positive_contract:cmd/app/main_test.go` among
  its reported gaps.

### Requirement: The positive-contract obligation reads declared tests and history

A test file SHALL be one that a code language's own test convention names, and a negated
assertion one that the language declares. The history SHALL be the effective record roots, the
retained roots, the changelog and the decision records.

#### Scenario: A helper module beside the tests

- **WHEN** `tests/helpers.py`, which no test convention names, holds the only other occurrence of a
  value that a test denies
- **THEN** the value counts as held outside the tests, and the paradigm reports no gap for it.
