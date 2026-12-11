## 1. Declare the aggregate in the CI source

- [x] 1.1 Add `ethos:hosted-checks` to the GitLab job block of `.config/ci/pipeline.cue`: image and
      bootstrap as the other GitLab jobs, stage `verify`, rules
      `$CI_PIPELINE_SOURCE == "push" && $CI_COMMIT_BRANCH != "main"`, `needs` the three jobs with no
      `optional`, a script that echoes the asserted set and exits zero. Its completion condition:
      `cue vet` accepts the file and the job appears once in it.
- [x] 1.2 Regenerate `.gitlab-ci.yml` from the CUE through the repository's projection command. Its
      completion condition: the projected file holds `ethos:hosted-checks` with the three names
      under `needs`.

## 2. Prove the projection and the graph

- [x] 2.1 Run the projection check (`ethos lane project --check`). Its completion condition: pass,
      with no difference between the CUE and the projected file.
- [x] 2.2 Add or extend the test that reads the projected pipeline, asserting the aggregate's rules
      and that its `needs` list is exactly the three jobs and none is `optional`. Its completion
      condition: the test fails against the pre-change file and passes after 1.2.
- [x] 2.3 Run the checks that need no proof slot on the head being proposed: `ruff format
      --check` and `ruff check` under `.config/checks/ruff/ruff.toml --target-version py312`, the
      architecture tests under `.config/checks/pytest/pytest.toml`, and `ethos lane project
      --check`. Its completion condition: all three pass. The repository's whole aggregate runs in
      the proof slot at landing, not here.

## 3. Close the Change

- [x] 3.1 Record in the Change what was verified locally and what remains unproved (no hosted
      pipeline has yet run with the aggregate). Its completion condition: the design note or task
      text names the unproved item.
- [x] 3.2 Archive the Change at the head these checks name, with every task above complete. Its
      completion condition: the archive commit exists and the Change is no longer under
      `openspec/changes/`.

## Workflow follow-up

- Land the archived head in its own lane under a host ticket (`ethos host run --wait 14400 --root
  <lane> -- <command>`) and see the lane report the landing passed. The full proof runs there and
  in its own slot, not in this Change's tasks.
