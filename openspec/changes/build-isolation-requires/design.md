# Design

## Context

Hatchling builds ETHOS in an environment that holds only `[build-system] requires` and their
dependencies. Two hooks run ETHOS's own code there. The version hook (`[tool.hatch.version]`,
`source = "code"`) imports `src/ethos/adapters/repo/runtime/source.py` and evaluates
`source_distribution_version()`; it runs for editable and wheel builds alike. The wheel and sdist
targets' custom hook (`tools/ci/openspec_runtime_hook.py`) imports further ETHOS modules by name
through `_source_module` and returns early for an editable build.

The version hook's graph reaches `ethos.repository.paradigm.gap`, which imports `markdown_it` at
module scope. The custom hook's graph also reaches `ethos.adapters.repo.runtime.host_store`, which
imports `platformdirs`, and `ethos.repository.registry.docs.registry`, which imports `yaml`. None of
the three distributions is a declared build requirement. `pydantic` is declared, and `packaging`
arrives as hatchling's own dependency.

## Goals / Non-Goals

**Goals:**

- Every third-party module that either build hook imports is provided by the declared build
  requirements or their dependency closure.
- A regression names the first module that is not, before a Forge does.

**Non-Goals:**

- Changing which modules the hooks import, or making product modules import lazily for a build
  concern.
- Building a wheel or syncing an environment inside the test suite.

## Decisions

1. **Declare the requirements instead of moving the imports.** The hooks deliberately run the
   product's own identity and supply code, so that a build and a running product compute the same
   facts. Declaring the three distributions keeps that single owner; hiding an import behind a
   function would leave the next module-scope import to fail the same way. The floors repeat those
   of `[project] dependencies`, as `pydantic`'s already does.
2. **Model the isolated environment, not a build.** The regression computes the dependency closure
   of the declared requirements from installed metadata, evaluating markers for the running
   interpreter. A child interpreter started with `-I` puts a finder first on its meta path that
   refuses any top-level module installed by a distribution outside that closure, while the
   product's own source and the standard library import normally. The child then imports the
   version hook's module and calls the function its declared expression names, and imports every
   module that the custom hook names through `_source_module`; both are read from the declarations,
   so a new entry is covered without editing the test. A library's guarded optional import, such as
   `markdown_it`'s `linkify_it`, stays optional exactly as it does in a real isolated build. A real
   isolated build takes minutes and needs the Node supply; this check takes under a second.
3. **Fail where an isolated build fails.** The child stops at the first refused import, so the
   assertion names that module and its distribution, which is the line to add; a second gap
   appears on the next run, as it would in a build.

Tools surveyed before writing the check (`tool-survey`, 2026-12-06 23:3x): no installed Skill,
library entry, agent CLI or local tool checks build requirements against a hook's import graph.
`uv build` and `uv sync` in isolation reproduce the failure but only one gap at a time, after
minutes, and need a prepared Node supply for the wheel.

## Risks / Trade-offs

- [The custom hook calls functions after importing; a call-time import there is not exercised by
  the check] → The version hook's function is called, which covers the path every build runs; the
  custom hook's functions resolve supply and identity from modules whose imports the check loads.
  An isolated wheel build in the hosted release pipeline remains the final word.
- [The closure is read from the development environment] → Every declared build requirement is
  installed in the locked development environment; a requirement that is not installed fails the
  check instead of passing it.
