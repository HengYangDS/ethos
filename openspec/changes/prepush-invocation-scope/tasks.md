# Tasks

## 1. Defect entry and fix

- [x] 1.1 Write `defects/prepush-hook-revalidates-attestation-set.md` (closed, since
      v0.3.0-beta.1) with the DDWG evidence. Done when the defect entry check reports it valid.
      `defect-entries-check.py` reported 107 entries, 1 closed, 0 malformed.
- [x] 1.2 Wrap the pre-push admission in `invocation_scope()` in
      `src/ethos/adapters/repo/hook/protocol.py`. Done when the pre-push branch of `execute_hook`
      runs inside a scope and the reference-transaction path keeps its own. Committed f3eb1b744.
- [x] 1.3 Add a regression test in `tests/unit/adapters/repo/hook/test_protocol.py` proving one
      pre-push invocation shares one `invocation_fact` observation across two updated refs.
      Done when the test fails without the change and passes with it. The test failed on the
      base code and passed with the change, in the lane's worktree.
- [x] 1.4 Pass the full precheck at the committed head. Done when the precheck passes with no
      finding. Precheck pps-pc1 passed at f3eb1b744 (tree b655a76e) with 0 findings: 59 of 582
      test files, 613 passed, 1 skipped.

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing
  admits it. It is no task box: a box that only the proof can tick would keep the Change from
  its archive.
