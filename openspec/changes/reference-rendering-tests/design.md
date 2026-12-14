# Design: Reference Rendering Tests

## Context

See `proposal.md`, Why. The module's rendering mutates `sys.argv[0]` while Cyclopts renders, and
`tests/architecture/test_command_reference.py` runs it in a fresh process on purpose: Cyclopts lists
commands in declaration order, so an in-process render can differ from the committed page once an
earlier test declared other commands.

## Goals / Non-Goals

- Goal: every added line of `reference.py` runs under a direct test, without weakening the
  architecture test that guards the committed page.
- Non-goal: changing the writer, the page, or the architecture test's subprocess design.

## Decisions

1. **A direct test asserts the stable shape, not the page.** In this process the page's ordering can
   differ, so the test asserts the head the writer signs, that the body begins with a level-two
   heading, and that the hidden `lane`, `hook` and `release` groups appear — never the full text.
2. **`main()` writes what `render()` returns.** The test creates `docs/reference/` under a temporary
   root (the module does not create it) and reads the file back; equality with `render()` covers
   line 51 and pins the writer to the renderer.
3. **The `__main__` entry runs through `runpy`, not a subprocess.** `runpy.run_module` with
   `run_name="__main__"` executes the guard in this process, so coverage sees line 55; a subprocess
   would report the lines in the child only.

## Risks / Trade-offs

- An in-process render after other tests may order commands differently → the test asserts only
  shape and membership, never the full page; the architecture test keeps guarding the page itself.
- `runpy` registers the command catalog a second time in the same process → the catalog's
  registration is a dict-keyed registration, and the test suite passed with it in place; if a future
  change makes registration non-idempotent, this test fails loudly rather than silently.
- The repo-wide audit test no longer asserts that `audit_for_root` receives no
  `write_admission_gaps` key → that assertion pinned a parameter that the audit does not read, and
  its absence is not a behaviour: the audit's own tests cover which gaps it reports. The removal is
  accepted, and the test keeps its positive claim — the product audit forwards the tracked list.
- The command reference's tests do not assert this repository's pytest carrier `pythonpath` → the
  ruling of 2026-11-14 (recorded in `defects/pytest-carrier-pythonpath-ruling-undocumented.md`)
  makes a carrier outside the root declare none, and `configuration-reference-gaps` plans to drop
  this one. An assertion that the source tree is importable would pass through an editable install
  and an inherited `PYTHONPATH` alike, so it pinned a mechanism scheduled to go. The surviving
  contract, that a run imports this checkout's copy, is asserted by name in
  `tests/architecture/test_pytest_configuration.py`.
