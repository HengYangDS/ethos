# Tasks

## 1. The repair

- [ ] 1.1 Write `test_python_library_composition_names_the_running_interpreter` in
      `tests/unit/adoption/test_python_starter.py`: compose the python-library starter with
      `HOME` at an empty directory and `PATH` reduced to `git`'s and `ssh-keygen`'s
      directories. Done when it fails with the missing-interpreter detail on the current tree.
- [ ] 1.2 Name the running interpreter in `_align_version_source`'s `uv lock`
      (`--python sys.executable`). Done when 1.1 passes and
      `tests/unit/adoption/test_python_starter.py` passes whole.
- [ ] 1.3 Run the modules that read the changed code (`tests/unit/adoption/`, the starter
      plan tests) and the declared static checks on the lane. Done when they pass.

## 2. Close

- [ ] 2.1 Independent review of the lane's whole diff; answer its findings in code or design.
- [ ] 2.2 Full precheck alone in its ticket, archive the Change, the archived tree's
      `PRECHECK_SINCE` ticket, the full proof alone in its ticket; land; publish both peers'
      `dev` and `main`; retire the lane.
