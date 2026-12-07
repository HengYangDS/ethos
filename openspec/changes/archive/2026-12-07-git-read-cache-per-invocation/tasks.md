# Tasks

## 1. Sharing within one invocation

- [x] 1.1 In `src/ethos/adapters/repo/invocation_facts.py`, add a generation to the invocation
      scope: every `run_git` call whose command is not a declared read increments the generation
      before it runs, and declared read keys carry it. Done when a unit test counts child
      processes: the same declared read twice starts one process, and an undeclared command
      between two identical reads makes the second start a process and observe the effect.
- [x] 1.2 Declare the measured mutable reads by argv shape: `rev-parse HEAD`, `rev-parse
      --verify <ref>`, `branch --show-current`, `worktree list --porcelain -z`, `for-each-ref`
      over `refs/ethos/attestations-set`, and `check-attr --source <object>`. Done when each
      shape has a test where an identical repeat starts one process and a repeat after an effect
      starts two.

## 2. The repository constant

- [x] 2.1 Serve `rev-parse --git-common-dir` as an invocation fact keyed by the resolved root
      and the configuration overlay. Done when a test asks it many times in one invocation and
      counts one process, and a test that moves the repository layout observes the new value
      afterwards.

## 3. The switch

- [x] 3.1 `ETHOS_GIT_SHARE_READS=0` restores per-call execution; the default is on. Done when a
      test asserts the default shares and the switch disables it, and the measurement below
      names the value it used.

## 4. Measurement

- [x] 4.1 Record the after reading on the same case as the baseline (2026-12-07 at `77c19792`:
      3,111 Git commands of 211 argument tuples, and 2,128 child processes with the switch off for
      `test_identity_transition_is_explicit_and_target_scoped[accepted-sync-loss]`). After: 1,989
      child processes with the sharing on, 139 fewer; the wall time of that case was too
      load-dependent tonight to claim (34 to 56 s across runs, either switch). Both numbers are
      this task's record.
- [x] 4.2 Name why the gain is smaller than the duplicate ratio suggests: 93% of calls repeat an
      argument tuple, but most repeats span invocations (17 per case) and the immutable-object
      cache already served the shareable ones; what remained inside one invocation is 139
      processes in this case. The gate's wall time is aggregate per-invocation cost, not the
      top-20 tail.

## 5. Validation

- [x] 5.1 `openspec validate git-read-cache-per-invocation --strict` passes.

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing
  admits it; it is no task box. Its `unit-architecture` duration is the gate's after reading
  against the 2,367.1 s measured at `77c19792`; record it in the retrospective.
- The next release carries the Change; no document or option changes.
