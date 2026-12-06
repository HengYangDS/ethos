# Tasks

## 1. Build requirements

- [ ] 1.1 Add a regression that runs both build hooks' imports with only the declared build
      requirements' closure importable. Done when it fails at the lane's base and names
      `markdown_it` (markdown-it-py).
- [ ] 1.2 Declare `markdown-it-py`, `platformdirs` and `pyyaml` in `[build-system] requires` at the
      floors of `[project] dependencies`. Done when the regression passes and
      `uv sync --locked --group dev` builds the editable distribution in an isolated environment.
- [ ] 1.3 State in `source.py`'s module docstring the condition under which it is build-isolation
      safe. Done when the docstring names the declared build requirements and the regression.

## 2. Acceptance

- [ ] 2.1 Build the wheel in isolation at the lane head. Done when `uv build --wheel` succeeds with
      the prepared Node supply and the wheel's version is the head's development version.
- [ ] 2.2 Pass readiness at the lane head. Done when `ethos prove --readiness --execute` passes every
      gate that it runs on the committed head.

## Workflow follow-up

- The hosted ETHOS CI on `dev` turns green on both Forges after the landing; the beta.14 release
  lane opens from that head.
