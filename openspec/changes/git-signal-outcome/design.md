# Design

## Context

See proposal.md for the incident: a Git process killed by SIGABRT (return code -6) was read as an
ordinary refusal by `patch_workspace.patch_applies`, which returns `completed.returncode == 0`.
The same read exists along the whole patch admission chain, because `run_git` passes the
process's return code through as it is.

Two facts shape the fix:

- `process_adapter.run_command` returns a `CompletedProcess` with the raw return code when
  `check=False`, and raises `subprocess.CalledProcessError` (carrying the same negative return
  code) when `check=True` calls `check_returncode()`.
- `GitExecutionError` subclasses `ProcessExecutionError`, which subclasses `OutcomeError`,
  which subclasses `ValueError`. Every `except (OSError, ValueError)` around a Git call already
  catches a `GitExecutionError` today (the timeout and spawn-failed cases); the admission
  handlers convert it into their own gap codes.

## Goals / Non-Goals

- Goal: no caller of the Git adapter can read a signalled Git as an exit status, checked or not.
- Goal: the patch admission chain carries `git_process_signaled` with verdict unknown, and keeps
  its write protection and every current answer for positive exit statuses.
- Non-goal: retrying a signalled Git, or diagnosing the abort.
- Non-goal: changing how handlers outside the admission chain classify a Git `ValueError`
  (`_marks` falls back to no marks, which exempts nothing; the hook protocol blocks; dirty
  provenance reports unavailable).

## Decisions

### 1. One boundary in the Git adapter, not one check per caller

`run_git` and `run_network_git` raise `GitExecutionError(GIT_PROCESS_SIGNALED)` when the return
code is negative: after `run_command` returns (the `check=False` case) and from the caught
`CalledProcessError` (the `check=True` case). The check sits in the adapter because 281 of the
381 call sites pass `check=False` and compare `returncode` themselves; fixing each reader leaves
the next one free to forget.

Alternative rejected: make each caller test `returncode < 0`. It duplicates the rule at each
site and cannot cover Python's `check_returncode`, which raises for any non-zero code.

### 2. Negative return code is the signal mark

POSIX wait status as Python reports it: a process killed by a signal has `returncode == -N`
(`subprocess.Popen.returncode` documentation; `CalledProcessError.returncode` keeps it). Exit
status 1 and 128 are positive and stay answers. On Windows `subprocess` returns the unsigned
exit code, so the mark does not fire there.

### 3. Verdict unknown by default for the code

`GitExecutionError` already defaults `git_process_timed_out` to verdict unknown. The signalled
code joins it: a Git that never answered observed nothing. `invocation.process_failure_result`
already maps it to the `git_execution` error boundary and the "verify the repository root and
rerun the command" next action, so no change there.

### 4. A signalled result is not retained

`run_git` retains a completed result under its sharing key for reuse. The raise happens before
`retain`, so a later call with the same key runs Git again instead of reusing an abort.

### 5. Re-raise `ProcessExecutionError` through the admission handlers

Three handlers wrap Git calls in `except (OSError, [UnicodeError,] ValueError)`. Since
`GitExecutionError` is a `ValueError`, each needs
`except process_adapter.ProcessExecutionError: raise` ahead of the broad clause:

- `patch_admission.patch_admission` (postimage observation; would report
  `prewrite_patch_postimage_failed`)
- `patch_admission.staged_artifact_admission` (would report
  `staged_artifact_observation_unknown:<exc>`)
- `index_prewrite.index_patch_prewrite` (would report `prewrite_index_observation_unavailable`)

Re-raise the family, not only `GitExecutionError`, so every process-adapter failure keeps its own
code and verdict. The sites that need no change, checked against the code:

- `patch_applies` returns `completed.returncode == 0`; a signal raises inside `run_git` first.
- `_observed`'s `git()` reads `done.returncode` only on a returned result; a signal raises before.
- `git_patch.unified_patch_changes` tests `native.returncode` on a returned result, and its
  `except (ValueError, TypeError, SyntaxError)` wraps the text parse only, not the Git call.
- `git_patch._stdout` raises its own `ValueError` only for a returned non-zero status.
- `index_prewrite._patch_scope`'s `except ValueError` wraps path arithmetic; the patch reading
  is outside it, and `index_patch_prewrite`'s new re-raise covers the call anyway.
- `index_prewrite._apply_candidate` runs inside `index_patch_prewrite`'s try, so its
  `run_git(..., check=False)` gaps are covered by the re-raise.

### 6. Git attributes keep their documented fallbacks

`is_repository_top` and `bound_documents` catch `CalledProcessError` only: a signal now raises
`git_process_signaled` instead of being read as "not the top" or "no tracked list", which
matches their docstrings' rule that only a Git that answered is an answer. `_marks` catches
`ValueError` on purpose and falls back to no marks, the pre-marks result that grants no
exemption; its docstring names the new code.

### 7. Remote availability moves to a sibling module

The boundary took `git.py` from 493 to 531 effective lines, over the 500-line code ceiling.
`remote_availability` and `remote_availability_not_probed` moved to
`src/ethos/adapters/repo/git_remote.py` (55 effective lines; `git.py` is now 482), and
`publication/inspection.py` reads them there. Behavior is unchanged.

## Risks / Trade-offs

- [A signal now raises where a caller used to receive a non-zero status] → broad handlers that
  catch `ValueError` receive `GitExecutionError` as before; only the three admission handlers
  change classification, and the others keep blocking or reporting unavailable. The existing
  suite and the parametrized admission cases cover the positive status paths.
- [A test that replaces `run_git` with a fake returning a negative `CompletedProcess` bypasses
  the adapter check] → tests exercise the boundary at `process_adapter.run_command`, the layer
  `run_git` calls; the fake-module tests in `test_patch_workspace.py` test record parsing only.
- [The signal number is needed to diagnose the host's abort] → the observation carries
  `signal`, `returncode` and both streams; the cause reads `signal 6`.
- [The host's Git aborts on the fixture `mode-after-the-file-lines`] → reproduced in this lane:
  before the fix that test passed through `application failed`, and after the fix the real Git
  raised `git_process_signaled`. The two mode-line fixtures are now in their own test, which
  asserts either a refusal or a signalled unknown outcome and never lets a signal satisfy the
  refusal assertion.

## Migration Plan

No configuration or data change. Reverting the commit restores the previous behaviour.
