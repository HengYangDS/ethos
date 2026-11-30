# Tasks

## 1. The shape and the reading

- [ ] 1.1 In `src/ethos/repository/policy/quality_reports.py`, make a range's count a strict
      integer of either sign, keep the two offsets non-negative, and add `node_script_ran`, which
      reads a validated script as run when one of its counts is not zero. In
      `src/ethos/adapters/gates/javascript/behavior.py`, name the executed scripts through it.
      Done when `tests/unit/repository/policy/test_quality_reports.py` holds a wrapped count as
      valid and as run and a zero count as not run, and refuses a negative offset, a reversed
      range, a fractional count and a boolean count; each mutant of those product sentences fails
      the module in a scratch copy; the module passes under Python 3.12, 3.13 and 3.14; and Ruff,
      its format check and Ty accept the three files.
- [ ] 1.2 Send one real wrapped counter through the gate at the lane's head. Done when
      `behavior_observation` passes with no required gap for a repository whose test runs a block
      2,200,000,000 times, and c8's report counts that block's branch as not covered.

## 2. The release note

- [ ] 2.1 State the repair and what stays under `Fixed` in the unreleased entry of `CHANGELOG.md`.
      Done when the entry names the gap code, the condition and c8's lower branch figure, and
      Prettier and Vale accept the file.
