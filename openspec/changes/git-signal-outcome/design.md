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

Every admission handler that wraps a Git call in `except (OSError, [UnicodeError,] ValueError)`
needs `except ProcessExecutionError: raise` ahead of the broad clause, because
`GitExecutionError` subclasses `ProcessExecutionError`, which subclasses `ValueError`. Re-raise the
family, not only `GitExecutionError`, so every process-adapter failure keeps its own code and
verdict. The handlers changed:

- `patch_admission.patch_admission` (postimage observation; would report
  `prewrite_patch_postimage_failed`)
- `patch_admission.staged_artifact_admission` (would report
  `staged_artifact_observation_unknown:<exc>`)
- `index_prewrite.index_patch_prewrite` (would report `prewrite_index_observation_unavailable`)
- `patch_admission.profile_repair_scope` through `_profile_repair_identity` (the committed
  identity read; would report `profile_repair_identity_unavailable`)
- `staged_tree.staged_tree_scope` (the staged evaluation; would report
  `openspec_tree_projection_missing:<type>`, and the working files' answer would stand)
- `paths.check_write_paths` through `_projection_outputs` and `_tracked_and_ignored` (the
  projection, tracked and ignore reads; would report `projection_ownership_unknown`,
  `prewrite_tracked_observation_unavailable` or `prewrite_ignore_observation_unavailable`)
- `current/resolution._resolve_without_workspace_intent` (the committed intent read; would block
  with the signal as its gap)

`_profile_repair_identity`, `_projection_outputs` and `_tracked_and_ignored` also keep the two
pinned functions' cognitive complexity from growing: `profile_repair_scope` fell from 18 to 14
and left `decision-density-baseline.json`; `check_write_paths` fell from 37 to 29.

The sites that need no change, checked against the code:

- `patch_applies` returns `completed.returncode == 0`; a signal raises inside `run_git` first.
- `_observed`'s `git()` reads `done.returncode` only on a returned result; a signal raises before.
- `git_patch.unified_patch_changes` tests `native.returncode` on a returned result, and its
  `except (ValueError, TypeError, SyntaxError)` wraps the text parse only, not the Git call.
- `git_patch._stdout` raises its own `ValueError` only for a returned non-zero status.
- `index_prewrite._patch_scope`'s `except ValueError` wraps path arithmetic; the patch reading
  is outside it, and `index_patch_prewrite`'s new re-raise covers the call anyway.
- `index_prewrite._apply_candidate` runs inside `index_patch_prewrite`'s try, so its
  `run_git(..., check=False)` gaps are covered by the re-raise.
- `current/resolution`'s second `load_profile_commitment(files, change_id=change)` call passes no
  `tree_ref`, so it reads the working files and no Git answer is involved.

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
`publication/inspection.py` reads them there through one ternary. Exit statuses keep the
previous answer; a signalled probe is no availability answer, so `remote_availability` raises
`git_process_signaled` with verdict unknown instead of reporting `ls_remote_failed` with a
negative exit code.

## Risks / Trade-offs

- [A signal now raises where a caller used to receive a non-zero status] → broad handlers that
  catch `ValueError` receive `GitExecutionError` as before; only the admission handlers listed
  under Decision 5 change classification, and the others keep blocking or reporting unavailable.
  The existing suite and the parametrized admission cases cover the positive status paths.
- [A test that replaces `run_git` with a fake returning a negative `CompletedProcess` bypasses
  the adapter check] → tests exercise the boundary at `process_adapter.run_command`, the layer
  `run_git` calls; the fake-module tests in `test_patch_workspace.py` test record parsing only.
- [The signal number is needed to diagnose the host's abort] → the observation carries
  `signal`, `returncode` and both streams; the cause reads `signal 6`.
- [The host's Git aborts on the fixture `mode-after-the-file-lines`] → the unit tests never feed
  that patch to a real Git process. The signalled outcome is exercised with a simulated negative
  return code at `process_adapter.run_command`, the refusal with a simulated positive exit, and
  the mode paths with safe samples (`_EDIT`, `_EXECUTABLE`, `_NEW_LINK`) or with
  `_LINK_MODE_LATER` and `_LONE_LINK_MODE` behind a simulated apply. No unit test starts a Git
  expected to abort.

## Review findings (2026-12-20)

The model review of `d660b136f` found one comment; the independent reader of
`695fb13d8..ae437f953` found seven. Each is answered here and in the commits after
`ae437f953`.

1. Model review (medium, `tests/unit/adapters/admission/test_patch_workspace.py`): the
   `pytest.raises` match was widened to accept `git_process_signaled` beside the refusals.
   Answered in `8b7ae2ae3` by asserting the two outcomes apart, and then revised for Codex's
   request: the mode-line patch that makes the host's Git abort is no longer fed to a real Git.
   The signal test uses a safe patch with a simulated `-6`, the refusal test a simulated exit
   status 1 or 128, and the mode path the safe `_NEW_LINK`, `_NEW_SUBMODULE`, `_LINK_MODE_RETURN`
   and `_EXECUTABLE` samples.
2. Reader finding 1: `profile_repair_scope` caught a signalled Git in
   `historical_repository_identity` as `profile_repair_identity_unavailable`. Re-raise added in
   `_profile_repair_identity`; test
   `test_a_signalled_git_while_comparing_profile_identity_propagates`.
3. Reader finding 2: `staged_tree_scope` caught a signalled Git in `evaluate` or the projection as
   `openspec_tree_projection_missing:<type>`. Re-raise added; test
   `test_a_signalled_git_in_the_staged_evaluation_propagates`.
4. Reader finding 3: `check_write_paths` caught a signalled Git in the projection, tracked and
   ignore reads as `projection_ownership_unknown` or `prewrite_*_observation_unavailable`.
   Re-raise added through `_projection_outputs` and `_tracked_and_ignored`; test
   `test_a_signalled_git_while_observing_paths_propagates`.
5. Reader finding 4: the moved `remote_availability` now raises on a signalled probe. Kept, since
   a signal is no availability answer; Decision 7 states it and
   `test_a_signalled_remote_probe_is_no_availability_answer` covers it.
6. Reader finding 5: `_resolve_without_workspace_intent` caught a signalled Git in the committed
   intent read as a block gap. Re-raise added; test
   `test_a_signalled_git_while_loading_committed_intent_propagates`.
7. Reader findings 6 and 7: unreachable lines removed from the mode-line test helper, and the
   two-step availability selection in `_remote_observations` became one ternary.

The model review of `7c1c5d992..c553425d9`, read after the lane was rebased onto `candidate/dev`,
returned two comments and stopped on the budget with eleven files unread; the independent
reader of those files is recorded in the round's triage.

8. Model review (medium, `tests/unit/adapters/admission/test_patch_workspace.py`): removing the
   mode-line cases left no coverage of mode-line-only patches. Answered by
   `test_a_mode_line_outside_the_header_is_refused_without_a_real_git_apply`: `_LINK_MODE_LATER`
   and `_LONE_LINK_MODE` pass through `unified_patch_changes` and `patched_workspace` with a
   simulated numstat and a positive apply exit status, asserting the `postimage application
failed` refusal while real Git never receives the patch.
9. Model review (medium, `src/ethos/adapters/repo/git_attributes.py`): `_marks` catches a
   signalled Git and falls back to no marks. Kept, as Decision 6 and the Non-Goals state: the
   fallback is the pre-marks result, which exempts no path and grants nothing; `is_repository_top`
   and `bound_documents` still raise the signal, and `_marks`' docstring names the new code.

Independent reader of the eleven files the model review left unread: no must-fix finding, two
should-fix test gaps and two optional notes.

10. Reader should-fix: `test_a_signalled_remote_probe_is_no_availability_answer` stubbed
    `run_command` but not `remote_availability_not_probed`, so the signal came from
    `git remote get-url` before the network probe. The baseline is now stubbed as in the sibling
    tests, and the test asserts the signalled command is `ls-remote`.
11. Reader should-fix: `is_repository_top` and `bound_documents` propagate a signal by Decision 6
    but had no signal test.
    `test_a_signalled_git_keeps_the_signal_raised_for_the_top_and_documents` adds one over both.
12. Reader note: the known-gaps entry below was wrong about `_attested_archive`; corrected here.
    `test_a_signalled_git_while_loading_committed_intent_propagates` now also asserts the command it
    read (`show`).
13. Precheck architecture gate (`test_no_behavior_is_implemented_twice`): the SIGABRT-simulating
    `run` closure existed twice, in `test_patch_workspace.py` and `test_index_prewrite.py`. Both
    tests now call `signalling_git` in `tests/support/subprocesses.py`; behaviour is unchanged.

Known gaps outside this Change, left for a later Change: `attested_archive_transition` in
`current/resolution.py` wraps `read_attestation_set` in `except ValueError`, and that read calls no
Git. `_attested_archive` in `adapters/openspec/lifecycle/archive_transition.py` does call Git:
`resolve_archive_head` and `current_tree`, both with `check=False`, sit inside `except TypeError,
ValueError` and return `None` as "no archived intent" when Git is signalled. That is the behaviour
before this Change, not a regression; moving those reads under the signal rule is left for a later
Change, as are `git_admission.py`, `publication.py` and the commitment archive-transition handlers,
which catch `ValueError` around file reads, not Git calls.

## Migration Plan

No configuration or data change. Reverting the commit restores the previous behaviour.
