# Proposal

## Why

ETHOS's own distribution no longer builds in an isolated environment. Hatchling reads the version
by running `source_distribution_version()` from `src/ethos/adapters/repo/runtime/source.py`, and
that module's imports now reach `markdown_it`, which `[build-system] requires` does not declare.
Every hosted ETHOS CI run on `dev` and `main` since that import landed stops in
`uv sync --locked --group dev` before any check runs, and the release's hosted qualification builds
the same distribution, so 0.2.0-beta.14 cannot be qualified until the build requirements match what
the build hooks import. The wheel target's custom build hook goes further and reaches `platformdirs`
and `yaml`, which are not declared either. No test builds the distribution in isolation, so nothing
refused these gaps before a Forge did.

## What Changes

- `[build-system] requires` declares `markdown-it-py`, `platformdirs` and `pyyaml` at the floors
  that `[project] dependencies` already declares, so the version hook and the wheel target's custom
  hook import only what an isolated build environment holds.
- A regression runs both hooks' imports in a child interpreter in which only the declared build
  requirements and their dependency closure are importable, as in an isolated build, and fails on
  the first undeclared module with the distribution that provides it.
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
version carried the defect: the import arrived after `v0.2.0-beta.13`, so no known-defect entry and
no changelog line are owed. The product's own runtime build passes `--no-build-isolation` and is
unaffected. Out of scope: moving these imports out of the hooks' graphs, which would change product
modules for a build concern, and the hosted pipelines' own definitions.
