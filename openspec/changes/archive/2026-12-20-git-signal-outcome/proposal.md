# Proposal

## Why

On 2026-12-20 at 15:58:18 local, the Xcode Git process aborted with SIGABRT during the
`mode-after-the-file-lines` case of
`test_a_patch_that_makes_another_kind_of_entry_is_refused` in
`tests/unit/adapters/admission/test_patch_workspace.py`, and the case passed (relayed from
Codex by the owner the same day at 16:57:57). By the parent process and the clock, Git ran from
18.493200 s to about 18.508016 s and the case passed at 18.510582 s. Simulated exit statuses 1,
128 and -6 gave the same result.

A Git process that a signal ends did not refuse the patch; it never answered. The Git adapter
runs every command through `run_git(..., check=False)`, and its callers read any non-zero status
as an answer: `patch_workspace.patch_applies` returns `False`, `_observed` raises `ValueError`
with "prewrite patch ... failed", `index_prewrite._apply_candidate` returns
`prewrite_patch_preimage_mismatch`. Treated as a refusal, an abort satisfies an assertion that
expects a refusal, as that case did.

## What Changes

- The Git adapter separates an exit status from a signal. A Git process whose return code is
  negative, ended by a signal, raises `GitExecutionError` with the new code
  `git_process_signaled` and verdict unknown, whether the call asked for `check` or not. A
  process that exited non-zero on its own, 1 and 128 included, keeps the result it answers
  today.
- Patch admission and index prewrite let that error through instead of converting it into their
  own codes: the preimage check, the postimage observation, the staged-artifact observation and
  the index observation report `git_process_signaled` with verdict unknown, not
  `prewrite_patch_preimage_mismatch`, `prewrite_patch_postimage_failed`,
  `prewrite_patch_invalid` or `prewrite_index_observation_unavailable`.
- `src/ethos/contracts/codes/gaps.toml` registers `git_process_signaled` with its owner.

Not breaking: every positive exit status keeps its present meaning, and every write protection
stays in place.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `adapters`: a Git process ended by a signal is no answer; an exit status is.
- `repository-governance`: patch admission and index prewrite report a signalled Git as unknown,
  never as a patch refusal.

## Impact

- `src/ethos/adapters/repo/git.py`: `GIT_PROCESS_SIGNALED`, the negative-status check in
  `run_git` and `run_network_git`, the default unknown verdict for the code.
- `src/ethos/contracts/codes/gaps.toml`: the new code.
- `src/ethos/adapters/admission/patch_admission.py` and `index_prewrite.py`: re-raise a
  `ProcessExecutionError` before the broad handlers that would read it as a `ValueError`.
- `src/ethos/adapters/repo/git_attributes.py`: docstrings name the new code.
- `src/ethos/adapters/repo/git_remote.py`: `remote_availability` and
  `remote_availability_not_probed` move here from `git.py`, which stays within the 500-line code
  ceiling; `src/ethos/application/publication/inspection.py` reads them there.
- Unit tests beside each; the refusal test in
  `tests/unit/adapters/admission/test_patch_workspace.py` now holds a signalled Git apart from a
  refusal; `CHANGELOG.md`.

Out of scope: retrying a signalled Git, finding why Git aborts on this host, and the handlers
outside the prewrite admission chain that already treat a `ValueError` from Git as an unknown or
unavailable observation (dirty provenance, the hook protocol's blocked report, the marks
fallback, which grants nothing).
