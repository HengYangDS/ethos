# Design: the starter's lock names its interpreter

## Context

Formation composes the python-library starter in two steps: `uv init --lib … --python 3.12`
writes the project and its declared floor, then `_align_version_source` writes `VERSION`'s
value into the manifest and runs `uv lock --offline --no-python-downloads --no-config`.
Only the second step needs an interpreter, and it discovers one on the host. The product's
own acceptance ("an independently installed governed repository") runs the installed CLI
with a fresh `HOME` and a `PATH` holding only `git` and `ssh-keygen`; there `uv lock` finds
no Python >=3.12 (macOS `/usr/bin/python3` is 3.9) and formation stops with
`formation_starter_generation_failed`. See `proposal.md` for why this change exists.

Reproduction, 2026-12-12: the installed wheel's `adopt --create` preview passes with a warm
environment, fails with `HOME` fresh and `PATH=/usr/bin:/bin`, and either change alone keeps
it passing; `uv lock` run directly in that environment prints the missing-interpreter error,
and `uv lock --python <the running python>` prints `Resolved 1 package` and writes the lock.

## Goals / Non-Goals

- Goal: formation succeeds on a host with no discoverable Python, using the interpreter that
  runs the product.
- Non-goal: changing the formed project's declared `requires-python`, which is the starter's
  own portability statement, or teaching hosts and harnesses to expose a managed interpreter.

## Decisions

- **The lock names the interpreter that runs the product.** `uv lock --python` binds the
  resolution to the runtime the product itself uses; it replaces a discovery that the
  acceptance's minimal environment legitimately does not provide. The generator already
  names its floor this way (`uv init --python 3.12`), so the two steps share one convention.
- **The formed project's floor stays `>=3.12`.** Changing it would change every formed
  manifest and the expectation that records it, without improving portability.
- **Rejected alternative**: exposing a managed interpreter on `PATH` on each CI host and in
  the acceptance harness. That moves the dependency into every host and leaves the product
  unable to form on a bare one, which is the state the acceptance exists to test.

## Risks / Trade-offs

- On a host with several interpreters, `--python` fixes which one resolves the lock → the
  formed project has no dependencies, so the choice is visible only in `uv.lock`'s
  resolution, which stays derived from the project; the evolution path reuses the same call
  and is covered by its own plan tests.
- A future `uv` release may rename the flag → the regression test fails at the composition,
  which names the step, rather than inside a gate.

## Migration Plan

No deployment step: the changed call ships inside the next product build, and a host that
could already discover an interpreter keeps the same result. Rollback is reverting the one
argument.

## Open Questions

None.
