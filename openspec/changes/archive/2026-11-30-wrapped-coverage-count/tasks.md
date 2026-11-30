# Tasks

## 1. The shape and the reading

- [x] 1.1 In `src/ethos/repository/policy/quality_reports.py`, make a range's count a strict integer
      of either sign, keep the two offsets non-negative, and return from
      `validate_node_precise_coverage` each script's URL with whether it ran, which is that one of
      its counts is not zero. In `src/ethos/adapters/gates/javascript/behavior.py`, read the
      executed scripts and the test-runner scripts from that result, so that each raw file is read
      and parsed once. Done when `tests/unit/repository/policy/test_quality_reports.py` holds a
      wrapped count as valid and as run, a zero count as not run and a second script apart, and
      refuses a negative offset, a reversed range, a count of 1.5, of 1.0, of `true`, of `"1"` and
      an absent count; each mutant of those sentences of the policy module fails the module in a
      scratch copy; the module passes under Python 3.12, 3.13 and 3.14; and Ruff, its format check
      and Ty accept the changed files. Read 2026-12-01 at 2a9e88559: the module passes in the lane
      under Python 3.14, 79 of 79, and under 3.12.16 and 3.13.18 in a scratch copy that holds the
      lane's bytes; 11 mutants of the policy module's sentences each fail it in that copy; and the
      static pre-check (Ruff, its format check and Ty over the tree) reports 0 findings.
- [x] 1.2 Send one real wrapped counter through the gate at the lane's head. Done when
      `behavior_observation` passes with no required gap for a repository whose test runs a block
      2,200,000,000 times, and c8's report counts that block's branch as not covered. Read
      2026-12-01 04:29 at 2a9e88559: for a repository whose test runs one block 2,200,000,000 times,
      `behavior_observation` gives the verdict pass with no required gap, and c8 reports 7 of 7
      lines and statements and 2 of 3 branches: every line ran, and one branch reads as not covered.
- [x] 1.3 Hold the gate's three readings of the raw files by tests that run Node. Done when
      `tests/unit/adoption/quality/provenance/test_public.py` reads a generated input whose counters
      are all zero as unexecuted and a raw file changed under c8 as
      `javascript_native_coverage_input_changed`,
      `tests/unit/adoption/quality/test_javascript_composition.py` reads an outer test run without
      its events as `javascript_native_events_incomplete`, and each mutant of those sentences of the
      gate fails one of them in a scratch copy. Read 2026-12-01 at 2a9e88559: the three tests pass
      in the lane, and 5 mutants of the gate's three sentences each fail one of them in a scratch
      copy that holds the lane's bytes.

## 2. The release note

- [x] 2.1 State the repair and what stays under `Fixed` in the unreleased entry of `CHANGELOG.md`.
      Done when the entry names the gap code, the condition and c8's lower branch figure, and
      Prettier and Vale accept the file. Read 2026-12-01 at 2a9e88559: the entry under `Fixed` names
      `javascript_native_coverage_invalid`, a block that ran `2**31` times or more in one test
      process, and c8's branch figure, one branch low for each wrapped block; Prettier and Vale
      accept the file.
