# Design

## Context

See proposal.md for why. The documentation length rule lives in
`src/ethos/repository/registry/docs/health.py`: `current_document_length_gaps` counts the nonblank
lines of every path the authored selection returns and reports each one over the repository's
`document_nonblank_lines` ceiling. The authored selection is
`authored_document_paths(registry, tracked_documents, generated_outputs)` in
`src/ethos/repository/registry/docs/registry.py`: tracked `.md` paths and registered pages, less
retained originals, less declared projection outputs, less OpenSpec history. The one current
exemption is the release-contract changelog.

The repository already declares a file as received or generated in `.gitattributes`, and the
format-selection, Markdown-lint, prose and configuration gates read that declaration through
`src/ethos/adapters/repo/git_attributes.py`. Nothing in the length rule reads it today.

## Goals / Non-Goals

**Goals:** one reading of the marks, shared by every reader of the docs report, so the ceiling and
every other documentation check answer from the same facts; a page outside the documentation root
and a mark that is not bound to the committed head lift nothing.

**Non-Goals:** any change to the ceiling, to a repository's parameter binding, to the registry's
page set, or to the page that motivates this Change.

## Decisions

**D1. The ceiling skips a marked registered page; nothing else about the page changes.** The rule
stops counting lines only. The registry still reads the page before the length check and still
refuses a symbolic link (`docs_source_unavailable`) or a page that is not UTF-8
(`docs_metadata_invalid`), and its metadata, title, command examples and links stay judged.
Rejected: taking received pages out of the registry's page list. An independent review of the first
form of this rule found that a line such as `docs/** linguist-generated` would empty the registry
and pass it, and that a shipped generated page would lose its installed-navigation check — a false
pass.

**D2. The mark is read as the authored selection already reads it.** `worktree_received_paths`
reads the `.gitattributes` files bound to the committed head, through the same worktree post-image
the format and prose gates use, so the length rule and those gates cannot disagree about what a
mark is. Rejected: reading `.git/info/attributes` or a configured attributes file. Those are local
Git state, not committed intent: a mark there would lift a committed page's ceiling without any
reviewed change.

**D3. One read feeds every reader.** `bound_documents` returns the tracked page list and the marks
in one call. The page list is what native Git lists under the root, at any directory inside the
worktree; the marks are read only at the repository top, where the bound read is right. Below it
the caller gets the pages it always judged and no mark, so the ceiling stays applied. The
registry gate, the governance audit and `ethos status` all take their lists from that one call, so
they cannot answer differently about the pages and the marks they judge. (The registry gate also
validates command examples against a console, which the audit does not run; that check is not this
rule's subject.) `None` has two sources — a root outside any worktree, and an `ls-files` Git
refuses — and both readers hand it on unchanged: the docs report judges the pages it finds on disk
then, and the governance audit takes that same answer rather than judging no page, so a refused
listing cannot pass one reader where the other blocks. A root outside any worktree raises at the
commit policy while its revision batch is unreadable (measured 2026-12-16), so the shared answer
differs only on the refused-listing path; where the policy declaration itself is broken, that
report returns and the docs section is composed with the same answer the registry gate gives. An
earlier draft of this rule answered `None` below the top; that sent both readers to what they could
discover on disk and dropped tracked pages outside the documentation root out of the judgement, so
it is withdrawn.

**D4. The statement names the mark's carriers.** The docs-registry input statement names
`.gitattributes` and `*/.gitattributes`, and the prose, Markdown-lint and configuration providers
gain the nested form, because the reading now reaches a nested attributes file. Nothing is skipped:
a gate whose inputs change is re-keyed and re-run.

**D5. The ceiling is not raised.** `document_nonblank_lines` keeps its declared default and no
`[paradigm.size]` row is declared for this repository. The owner set this on 2026-12-15 18:29: a
generated artifact is outside the ceiling, and the ceiling is never lifted for it. A raised
ceiling would loosen every authored page in the repository to admit one generated page.

## Risks / Trade-offs

- [A hand-written page marked `linguist-generated` escapes the ceiling] → it escapes nothing else:
  its metadata, title, examples and links are still judged, and the same mark already takes it out
  of the format, Markdown and prose gates; marking a page is a reviewed change to `.gitattributes`.
- [The length rule now reads Git where it read only the filesystem] → the reading is the worktree
  post-image that four gates already call, and a Git failure keeps Git's own error rather than
  silently lifting or lowering a ceiling.
- [A mark on a page outside the documentation root] → it lifts nothing: the bound set is
  intersected with the registry's pages, which live under the documentation root.
- [`provider.product-audit` keeps its own conversion of a refused listing] → that gate takes its
  own tracked list without the marks and reads a refused `ls-files` as no pages, so a broken index
  yields a missing-owner gap instead of a pass. Fail-closed, and it never read the marks; this
  repository's rules admit no such gate. Recorded rather than changed: the three readers D3 names
  take their lists from the one read.

## Migration Plan

The rule lands before the page that needs it. Landing order: this Change, then `ethos hook install`
so the installed runtime carries the rule, then the page's own Change, which lands under the runtime
that now accepts it. Reverting this Change restores the previous rule and needs no data change,
because no page in the tree depends on it yet.
