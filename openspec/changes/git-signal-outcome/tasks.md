# Tasks

## 1. The Git adapter answers only from a Git that ran to its end

- [x] 1.1 In `src/ethos/adapters/repo/git.py` add `GIT_PROCESS_SIGNALED`, default it to verdict
      unknown in `GitExecutionError`, and raise it from `run_git` (both the returned negative
      return code and a negative `CalledProcessError`) and `run_network_git`. Done when unit
      tests with a simulated `process_adapter.run_command` show a negative return code raising
      `git_process_signaled` with verdict unknown for `check=False` and `check=True`, while
      exit statuses 1 and 128 keep the old result and error.
- [x] 1.2 Register `git_process_signaled` in `src/ethos/contracts/codes/gaps.toml` under
      `adapters.repo`. Done when the gap-registry architecture test passes.

## 2. Patch admission and index prewrite surface the signalled Git

- [x] 2.1 In `src/ethos/adapters/admission/patch_admission.py` re-raise
      `ProcessExecutionError` before the broad handlers of `patch_admission` and
      `staged_artifact_admission`. Done when a simulated signal in `patch_applies` raises
      `git_process_signaled` and `patch_admission` reports `git_process_signaled` with verdict
      unknown instead of `prewrite_patch_preimage_mismatch` or
      `prewrite_patch_postimage_failed`, while exit status 1 still reports
      `prewrite_patch_preimage_mismatch`.
- [x] 2.2 In `src/ethos/adapters/admission/index_prewrite.py` re-raise `ProcessExecutionError`
      in `index_patch_prewrite`. Done when a simulated signal in the candidate apply reports
      `git_process_signaled` with verdict unknown instead of
      `prewrite_patch_preimage_mismatch` or `prewrite_index_observation_unavailable`, and the
      real index and HEAD are unchanged.
- [x] 2.3 Update the docstrings in `src/ethos/adapters/repo/git_attributes.py` that list the
      `GitExecutionError` codes. Done when the docstring test or the module's tests pass.
- [x] 2.4 Add the changelog line under `## [Unreleased]`. Done when the documentation gate
      passes.

## 3. Integration

- [x] 3.1 Answer the independent review of this Change's code in code and in this design. Done
      when every finding is answered and the focused tests pass.
- [x] 3.3 Unit tests never start a Git process that the host is known to abort: the signalled
      outcome uses a simulated return code and the refusal and mode paths use safe samples. Done
      when the focused test modules pass and no test feeds the mode-line abort input to a real
      Git.

## Workflow follow-up

- Archive this Change, run the full proof on the archived head inside one host ticket, then
  land and publish.
