# Design

## Context

The entry records one behavior: under xdist the session-scoped guard in `tests/conftest.py` ends a
worker instead of the session, so a person who puts `--basetemp` inside the checkout sees a crash
report rather than the refusal the guard wrote. Nothing in the product reads `defects/`; the entry
exists for the person who loses a run and for whichever Change repairs the guard.

## Goals / Non-Goals

**Goals:** one entry in the YAML front matter form that names the guard, the observed symptom and the
workaround; a `since` that resolves to the release that introduced the guard; a changelog line.

**Non-Goals:** the repair itself, and any gate, test or shipped file reading `defects/`.

## Decisions

- **The entry names the guard, not the failing test.** The two observed runs crashed on different
  node ids, so the item is incidental; the guard's position in the worker is the behavior.
- **`since` is the first tag containing the guard's commit**, `v0.2.0-beta.7`, not the release in
  which the loss was met; the existing entries state the field the same way.
- **No spec delta.** No requirement or shipped behavior changes, the specs say nothing about
  `defects/`, and the Change sets `skip_specs`.

## Risks / Trade-offs

- The text could be read as blaming xdist. It names the worker as the place where the refusal ends,
  and its workaround is a path choice, not a downgrade or a patch.
