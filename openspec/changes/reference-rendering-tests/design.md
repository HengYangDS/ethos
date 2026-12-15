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
   read in `adapters`, and a `repository → adapters` import would close a cycle. The router that
   binds them is the one that already binds `retained_origins` (`_provider_report`), and
   `bound_received_paths` defaults to the tracked Markdown pages, so "which pages a mark can
   exempt" is answered once. Because the marks now decide the gate's answer, `provider.schemas`
   declares `.gitattributes` among its inputs, as the other document-reading providers do; a
   change to the rule alone re-keys the gate. What an author sees changes for exactly one page:
   before, a page over the ceiling was reported as
   `docs_length_exceeded:<path>:<count>><ceiling>` and blocked even when marked; after, a page the
   worktree marks `linguist-generated` or `linguist-vendored` is judged on every other docs
   obligation and the authored-length ceiling does not bound it. Every unmarked page keeps the
   ceiling. The two inputs the report judges with — the page set and its marks — are required
   parameters of `schema_validation_report`, not defaults, so a reader that omits them fails at the
   call instead of quietly judging a page the others exempt; `repository_audit` threads its own
   tracked list in, the router binds both names it declares, and `tools/ci/sessions.py:schemas()`
   reads the same two answers from the same owners. The docs report inside `instances` receives
   that page set, so a tracked page outside the registry is judged by the audit and by this
   instance alike.

## Risks / Trade-offs

- An in-process render after other tests may order commands differently → the test asserts only
  shape and membership, never the full page; the architecture test keeps guarding the page itself.
- `runpy` registers the command catalog a second time in the same process → the catalog's
  registration is a dict-keyed registration, and the test suite passed with it in place; if a future
  change makes registration non-idempotent, this test fails loudly rather than silently.
- The repo-wide audit test asserts what the product audit forwards, not that it withholds a key →
  it keeps `tracked_documents`, adds `received_documents`, and keeps the assertion that no
  `write_admission_gaps` key is passed, which is a property of the captured call. The raising guard
  it used to install for `hook_runtime_binding` is not restored: `status` does not import that name
  (the callers are `inspection.py` and `land/closeout.py`), so the old guard patched an attribute
  the module never reads and could not fail either way. What that guard meant to pin — source
  correctness is independent of local mutation-runtime activation — is held by the module's
  imports, which this Change does not change.
- The command reference's tests do not pin this repository's pytest carrier `pythonpath` → the
  ruling of 2026-11-14 (recorded in `defects/pytest-carrier-pythonpath-ruling-undocumented.md`)
  makes a carrier outside the root declare none, and `configuration-reference-gaps` plans to drop
  this one, so the exact list cannot be pinned. Three properties replace it: every entry the
  carrier still declares resolves inside this checkout; a run imports this tree's `src` copy
  whichever route put it on `sys.path`; and a carrier that declares any entry declares the source
  root, which fails on a foreign tree today and holds trivially once the key is gone.
- The page-commit assertion reads `git show HEAD:<page>` with `check=False` → an untracked
  page makes the read fail rather than answer, so the captured read is what lets both
  not-committed shapes report its message instead of a traceback.
- Three stub tests of the status audit are gone rather than rewritten → two asserted a captured
  stub's arguments, and their claims live where they are observable: the bound reader's own unit
  tests say no mark is read below the top, and the length-exemption test measures the gap
  difference through `audit_for_root`, as the docs-registry pair proves the same gate at both
  levels. The third stub test is kept: no end-to-end route can make the bound read refuse, so it
  is the only way to observe the fallback.
