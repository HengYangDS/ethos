# Proposal

## Why

A person who builds a lane's environment with `uv sync` while Homebrew's `python@3.14` is on `PATH`
gets a venv based on that interpreter, and the full proof refuses it at its `local-install-smoke`
gate with `hook_runtime_interpreter_source_unavailable` after most of the proof has run: the check
admits only an installed, relocatable Python image source, and Homebrew's framework build is not
one. The refusal names the hook runtime source, not the venv's interpreter, so the cause is not
visible from it. The parallelism work of 2026-12-15 lost its first proof round to this, and no
entry under `defects/` says so.

## What Changes

- One entry is added under `defects/` in the YAML front matter form,
  `lane-venv-on-a-non-relocatable-python`. It states what a person sees, where the check sits, what
  was reproduced, and the workaround.
- Its `since` is `v0.2.0-alpha.5`: `require_python_image_source` came in `7afcae125`, and
  `git tag --contains 7afcae125` begins at that tag.

Not breaking: the accepted root's own venv is unaffected — it is built on the mise-installed
interpreter, whose layout the check admits.

Out of scope: making `uv sync`, or whatever builds a lane's environment, choose an admitted
interpreter, and making the refusal name the venv's base. Each changes how a lane's environment is
supplied or how a refused gate reports; that is a Change of its own.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes, so the Change sets `skip_specs`.

## Impact

- `defects/`: one entry added.
- `CHANGELOG.md`: one line under Unreleased, Changed.
