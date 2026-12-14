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
4. **The docs-registry report keeps the two answers to its own question apart.** `None` says the
   root is not a repository top and now never reaches the marks seam; `()` says a top with no
   tracked Markdown and reaches it unchanged, so a top with no page still reads the marks it has.
   Below the top the seam is not called at all, which saves its Git read; the seam keeps its own
   guard anyway, because other callers always ask it and a caller that forgot the condition would
   otherwise mark a page in a subdirectory. Measured by mutation: the gate itself is not
   observable through the report, since either guard alone leaves a nested page unmarked.
5. **One page gets one answer about the ceiling from every reader.** The docs report that the
   schema instance validates now receives the same bound marks as the status report and the
   docs-registry gate, so a page the worktree marks generated is exempted everywhere. The marks are
   passed in, never derived inside the report: `health.py` sits in `repository` and the marks are
   read in `adapters`, and a `repository → adapters` import would close a cycle.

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
  and an inherited `PYTHONPATH` alike, so it pinned a mechanism scheduled to go. What survives is
  the property, not the list: `test_the_carrier_names_no_source_outside_this_checkout` requires
  every entry the carrier still declares to resolve inside this checkout, which fails on a foreign
  tree today and holds trivially once the key is gone. A `..`-bearing entry that resolves inside
  the checkout passes, because the carrier's own entry has that form.
- The page-commit assertion reads `git show HEAD:<page>` with `check=False` → an untracked
  page makes the read fail rather than answer, so the captured read is what lets both
  not-committed shapes report its message instead of a traceback.
- Three stub tests of the status audit are gone rather than rewritten → two asserted a captured
  stub's arguments, and their claims live where they are observable: the bound reader's own unit
  tests say no mark is read below the top, and the length-exemption test measures the gap
  difference through `audit_for_root`, as the docs-registry pair proves the same gate at both
  levels. The third stub test is kept: no end-to-end route can make the bound read refuse, so it
  is the only way to observe the fallback.
