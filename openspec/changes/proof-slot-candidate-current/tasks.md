# Tasks: reading the candidate fresh while a proof waits

## 1. Read the candidate fresh

- [ ] 1.1 `candidate_current` reads `refs/heads/candidate/dev^{commit}` through `run_git` with
      `env={}` and `check=False`, taking `stdout.strip()` when `returncode == 0` and `""`
      otherwise, and the unused `git_stdout` import leaves `proof_slot.py`; verify
      `tests/unit/gates/test_proof_slot.py` passes.
- [ ] 1.2 A regression in `tests/unit/gates/test_proof_slot.py` enters `invocation_scope()`,
      takes the closure's first answer, moves `candidate/dev` with a commit, and asserts the next
      answer is False; verify the test fails on the old read and passes on 1.1.
- [ ] 1.3 `CHANGELOG.md` `[Unreleased] ### Fixed` records that the waiting proof now reads the
      candidate fresh; verify the change's lint and format run of `commit-change.zsh` passes on
      the changed files.

## 2. Verify the batch

- [ ] 2.1 The focused test files pass together and ruff check and format pass on every touched
      file with `.config/checks/ruff/ruff.toml`.
- [ ] 2.2 The architecture tests pass on the lane's content (gap registry, decision density,
      code size, owned literals).

## 3. Review

- [ ] 3.1 The lane's model review and triage answer each finding.

## Workflow follow-up

- The Change is archived and the full proof passes on the archived head. It is no task box: a box
  that only the proof can tick would keep the Change from its archive.
