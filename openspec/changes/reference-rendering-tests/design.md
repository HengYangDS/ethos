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
4. **The docs-registry report keeps the two answers to its own question apart.** `None` says Git
   refused the listing, so there is no tracked list to judge and the report reads the pages on
   disk; `()` says the listing answered with no page, a bare repository included, since Git lists
   nothing there. Inside a worktree the listing counts at the top or below it, while the marks are
   read only at the top: below it no mark exempts a page. Measured by mutation: the gate itself is
   not observable through the report, since either guard alone leaves a nested page unmarked. The
   merge with the advanced base settled this shape — the page set is honoured anywhere, and the
   provider's test pins both halves: the untracked page shows the page set is the tracked one, and
   the marked tracked page below the top that is still bounded shows that no mark exempts a page
   there; one earlier test of this Change that expected no tracked list below the top was deleted
   rather than kept beside that control.
5. **One page gets one answer about the ceiling from every reader that judges the ceiling.** The
   docs report that decides the ceiling receives the same bound marks wherever it is composed for a
   verdict: `docs_registry_report` at `provider.docs-registry` and the docs section of
   `governance_audit`, which `status` feeds from one `bound_documents` call. The marks are
   passed in, never derived inside the report: `health.py` sits in `repository` and the marks are
   read in `adapters`, and a `repository → adapters` import would close a cycle.
   `bound_documents` answers the page set and its marks as one read, so "which pages a mark can
   exempt" is answered once; `bound_received_paths` takes the list and adds only the top-level
   marks. `provider.schemas` is not one of those readers: it validates each
   instance's shape against its schema, and the docs-registry schema accepts any gap strings and
   any verdict, so the ceiling cannot reach its answer. It therefore takes neither the page set nor
   the marks; an earlier round of this Change bound them there, and the fourth review measured that
   the bindings changed no verdict while adding Git reads and a refusal to a gate that does not
   need Git, so they are removed and the docstrings say what that gate decides. What an author sees
   changes for exactly one page: before, a page over the ceiling was reported as
   `docs_length_exceeded:<path>:<count>><ceiling>` and blocked even when marked; after, a page the
   worktree marks `linguist-generated` or `linguist-vendored` is judged on every other docs
   obligation and the authored-length ceiling does not bound it. Every unmarked page keeps the
   ceiling. The mark is the tree's own declaration and matches by glob, so one line such as
   `docs/** linguist-generated` exempts every registered page from the ceiling, hand-authored ones
   included; that is the tree declaring it, every other docs check still applies, and tracked
   Markdown outside the registry stays bounded. The same door lets a change certify the size of the
   page it introduces: a page and its mark can land in one commit, so the ceiling no longer bounds
   a page that no reviewer has watched grow. Against that, a received page is the one class the
   ceiling was never meant for — third-party or generated text whose length its producer set.

## Risks / Trade-offs

- An in-process render after other tests may order commands differently → the test asserts only
  shape and membership, never the full page; the architecture test keeps guarding the page itself.
- `runpy` registers the command catalog a second time in the same process → the catalog's
  registration is a dict-keyed registration, and the test suite passed with it in place; if a future
  change makes registration non-idempotent, this test fails loudly rather than silently.
- The product-audit test asserts the public report, not a double's arguments → on a real, unarmed
  repository the hook runtime reports `write_admission_not_armed:` gaps (the positive control),
  and the product audit's report carries no `write_admission` gap, so a product audit that
  composed the local hook runtime fails it. The raising guard the base tree
  installed for `hook_runtime_binding` is not kept: `status` neither defines nor imports that name,
  so it could never fire. The marks `status` reads are measured where they decide something: the
  real audit test compares the unmarked and marked gap lists, and a refusing mark read leaves the
  ceiling applied.
- The pytest carrier's exact `pythonpath` list is pinned by a test that owns it → a test in
  `test_pytest_configuration.py` asserts the running session's effective value, so a missing,
  reordered or overridden list fails and the failure names the carrier rather than the
  repository-hygiene test that used to hold the line. The test beside it checks the other half —
  a run imports this tree's `src` copy whichever route put it on `sys.path` — so the change that
  drops the key under the ruling of 2026-11-14 replaces one assertion and keeps that property.
- The page-commit assertion reads `git show HEAD:<page>` with `check=False` → an untracked
  page makes the read fail rather than answer, so the captured read is what lets both
  not-committed shapes report its message instead of a traceback.
- The status audit's fail-closed case is measured on the real report rather than a double → it
  builds an over-ceiling registered page, patches the mark read to refuse, and asserts the real
  `audit_for_root` still carries the `docs_length_exceeded:` gap: a failed read leaves every name
  judged, which a double could only restate.
