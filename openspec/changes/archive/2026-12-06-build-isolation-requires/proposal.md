# Proposal

## Why

ETHOS's own distribution no longer syncs in an isolated environment. GitHub's bootstrap runs
`uv sync --locked --group dev`, which builds the editable distribution in Hatchling's isolated
environment, and Hatchling reads the version by running `source_distribution_version()` from
`src/ethos/adapters/repo/runtime/source.py`. That module's imports now reach `markdown_it`, which
`[build-system] requires` does not declare, so every GitHub ETHOS run on `dev` and `main` since that
import landed stops in that step before any check runs; the release qualification repeats the same
step. GitLab's bootstrap passes `--offline --no-build-isolation`, so its runs do not show the gap.
The wheel target's custom build hook goes further: it reaches `platformdirs` and `yaml`, and
`packaging` reaches it only as hatchling's own dependency. No test builds the distribution from the
declared requirements alone, so nothing refused these gaps before a Forge did.

## What Changes

- `[build-system] requires` declares `markdown-it-py`, `packaging`, `platformdirs` and `pyyaml` at
  the floors that `[project] dependencies` already declares, so the version hook and the wheel
  target's custom hook import only what an isolated build environment holds.
- A regression loads both hooks through Hatchling's own loaders in a child interpreter in which only
  the declared build requirements and their dependency closure are importable, as in an isolated
  build, and fails naming the first module that an import reaches without a declaration. It also
  refuses a distribution that a module of the loaded source imports at module scope unless
  `[build-system] requires` names that distribution itself, since a wheel hides what Hatchling
  imports but not what the product imports.
- The module docstring of `source.py`, which calls the module build-isolation safe, states the
  condition that makes it so and the check that holds it.

No requirement changes: the accepted distribution requirements already expect an accepted
checkout to build into a wheel with its development version, and this Change restores that.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`pyproject.toml` (`[build-system] requires`), one new test module, and one docstring. No released
version carried the defect in use, so no known-defect entry and no changelog line are owed, but not
because every gap is new: the `markdown_it` gap arrived after `v0.2.0-beta.13`, while the wheel
hook's `platformdirs`, `yaml` and `packaging` gaps predate it and were never reached. Every wheel
the product builds passes `--no-build-isolation` (`tools/ci/delivery/pipeline.py`,
`materialization/input_resolution.py`), an editor build returns before the custom hook runs, and
GitLab's bootstrap builds without isolation; only GitHub's isolated synchronization failed. Out of
scope: moving these imports out of the hooks' graphs, which would change product modules for a
build concern, and the hosted pipelines' own definitions.
