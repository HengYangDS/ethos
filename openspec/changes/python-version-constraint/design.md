# Design

## Context

Owner instruction C-47 (2026-12-25 20:33), C-12 (strong paradigm consistency) and C-46
(common parts sink into ETHOS). The paradigm already declares a Python module with
`version_key = "project.requires-python"` (`src/ethos/contracts/paradigm/paradigm.toml`),
and the existing spec requires a `>=` lower bound in `requires-python`. This Change adds
the allowed set of the whole constraint. Status: draft only.

## Goals / Non-Goals

Goals: one paradigm rule naming the two allowed `requires-python` forms for governed
repositories that use Python, ETHOS included, with a spec delta that corrects the
existing scenario and lower-bound sentence to the accepted forms. Non-goals: the enforcement code (base
development role), pinning tool versions, or changing any other ecosystem's version
declaration.

## Rule text

A governed repository (ETHOS included) whose `pyproject.toml` declares
`project.requires-python` SHALL declare exactly one of:

- `>=3.12,<3.15`
- `>=3.14,<3.15`

Whitespace around the comparison operators and the comma is ignored when comparing, as
PEP 440 allows. Any other form (a different lower bound, a missing upper bound, `==`
pins, `~=` ranges) is reported by the paradigm check. A Python repository that declares
no `requires-python` is reported by the existing ecosystem module requirement
(`Ecosystem modules lock their manifests`), not by a second gap.

## Decisions

- The spec delta modifies `Ecosystem modules lock their manifests` (its `>=` lower-bound
  sentence and its scenario `A repository declares its own Python version`, which wrote
  `>=3.14` with no upper bound) and adds `Python repositories declare one accepted version range`.
- One rule in the paradigm, enforced by ETHOS `status`/gate (base development role); a
  repository declares nothing beyond its `pyproject.toml`.
- `>=3.14,<3.15` is the narrower form for repositories that use 3.14-only features;
  `>=3.12,<3.15` is the default for the rest.

## Preconditions

- Ordering with `web-ingestion-benchmark`: its `pyproject.toml` declares `>=3.14` (no
  upper bound), so once the check refuses, it must land after that repository's first
  rebind Change, or the check starts as report and refuses later.
- Release window: after the `v0.3.0-beta.1` tag.

## Risks / Trade-offs

- A repository that pins `==3.12.*` in a test fixture (the spec has one example) is not a
  governed `pyproject.toml` declaration; the check reads only `project.requires-python`.
