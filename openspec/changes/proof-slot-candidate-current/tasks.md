# Tasks: reading the candidate fresh while a proof waits

## 1. Read the candidate fresh

- [x] 1.1 `candidate_current` reads `refs/heads/candidate/dev^{commit}` through
      `ref_head(root, ref, environment={})`, and the unused `git_stdout` import leaves
      `proof_slot.py`; verify `tests/unit/gates/test_proof_slot.py` passes.
      Done in `077e1966d` with `run_git(..., env={})` (the file's 45 tests passed on 2026-12-18
      15:11); `ref_head` replaced the direct call after the review finding (3.1), and the file's 45
      tests passed again on 15:53.
- [x] 1.2 A regression in `tests/unit/gates/test_proof_slot.py` enters `invocation_scope()`,
      takes the closure's first answer, moves `candidate/dev` with a commit, and asserts the next
      answer is False; verify the test fails on the old read and passes on 1.1.
      Done in `077e1966d`;
      `test_a_waiting_proof_sees_its_candidate_move_inside_an_invocation_scope` failed on the old
      read (`(True, True) != (True, False)`) and passed on the fix, same run.
- [x] 1.3 `CHANGELOG.md` `[Unreleased] ### Fixed` records that the waiting proof now reads the
      candidate fresh; verify the change's lint and format run of `commit-change.zsh` passes on
      the changed files.
      Done in `077e1966d`; the `commit-change.zsh` run of 15:45 passed md-width, md-spacing,
      ruff check and ruff format on the touched files.

## 2. Verify the batch

- [x] 2.1 The focused test files pass together and ruff check and format pass on every touched
      file with `.config/checks/ruff/ruff.toml`.
      `tests/unit/gates/test_proof_slot.py` ran alone (45 passed, 15:11); the two files had
      ruff check and format done by `commit-change.zsh` on 15:45.
- [x] 2.2 The architecture tests pass on the lane's content (gap registry, decision density,
      code size, owned literals).
      `arch-tests.zsh pscc4` passed all 45 files on content `f8a9eae6` (stamp 15:44:30); the
      code commit `077e1966d` carries that content's sources.

## 3. Review

- [x] 3.1 The lane's model review and triage answer each finding.
      Round 1 (`97a354b90..eaa0b1bbe`, 1 comment) found `candidate_current` restated `ref_head`;
      accepted and fixed in `b26852e1d`. Round 2 (`eaa0b1bbe..b26852e1d`, complete, 0 comments)
      read the fix; both triage files sit beside their records.

## Workflow follow-up

- The Change is archived and the full proof passes on the archived head. It is no task box: a box
  that only the proof can tick would keep the Change from its archive.
