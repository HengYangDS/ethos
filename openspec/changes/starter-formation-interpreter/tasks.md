# Tasks

## 1. The repair

- [x] 1.1 Write `test_python_library_composition_names_the_running_interpreter` in
      `tests/unit/adoption/test_python_starter.py`: compose the python-library starter with
      `HOME` at an empty directory and `PATH` reduced to `git`'s and `ssh-keygen`'s
      directories. Done when it fails with the missing-interpreter detail on the current tree.
- [x] 1.2 Name the running interpreter in `_align_version_source`'s `uv lock`
      (`--python sys.executable`). Done when 1.1 passes and
      `tests/unit/adoption/test_python_starter.py` passes whole.
- [x] 1.3 Run the modules that read the changed code (`tests/unit/adoption/`, the starter
      plan tests) and the declared static checks on the lane. Done when they pass.

## 2. Close

- [x] 2.1 Independent review of the lane's whole diff; answer its findings in code or design.
      Done: two comments on `c6665c91e`, both answered by `4a7a4995c`, whose review had none.
- [x] 2.2 Full precheck alone in its ticket. Done 2026-12-13 00:25 at tree `42d194100`: 0
      findings.

## Workflow follow-up

- After the archive: the archived tree's `PRECHECK_SINCE` ticket and the full proof, each alone in
  its ticket; land; publish both peers' `dev` and `main`; read both forges' host-conformance on the
  published head; retire the lane.
