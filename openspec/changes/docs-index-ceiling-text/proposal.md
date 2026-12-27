# Proposal

## Why

A directory README's index ceiling is the paradigm parameter `size.index_nonblank_lines`, default
100 nonblank lines. A repository may declare its own value in `.ethos/rules.toml`
`[paradigm.size]`, as the document-length paragraph of `docs/governance/docs-registry.md` says,
but the paragraph that governs directory READMEs names the parameter alone. di-effect read the
gap on 2026-12-27: its decisions register reached 99 nonblank lines (13 fixed lines and 86 rows,
one per decision record), and every further record adds a row, so the ceiling arrives with no
official way out in sight.

## What Changes

- `docs/governance/docs-registry.md`, the directory README paragraph: one sentence saying the
  index ceiling may be declared higher for the repository in `.ethos/rules.toml`
  `[paradigm.size]` within the paradigm's bound, with its reason, as for the document ceiling.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The requirement "A directory README is its index" already reads the repository's index
ceiling through the paradigm parameter; the sentence names where a repository declares it.

## Impact

One documentation paragraph. No code, no test, no gate, no specification and no ceiling.
