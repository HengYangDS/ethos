# Proposal

## Why

In a loose Markdown list, Prettier writes a blank line before a fenced code block that follows a
paragraph, and ETHOS's list rule removes that blank line again, so no layout of such an item passes
both tools. A governed repository whose own formatting gate runs plain Prettier then fails either
that gate or ETHOS's `markdown-lint` and `source-format`. The session that keeps rethinking-work met
it on 2026-12-13, and no entry under `defects/` says so.

## What Changes

- One entry is added under `defects/` in the YAML front matter form:
  `markdown-list-rule-unstable-under-prettier`. It states what a person sees, which tool writes and
  which removes the line, what was reproduced, and the workaround.
- Its `since` is `v0.2.0-beta.10`: the rule came in `f10df8694`, and `git tag --contains f10df8694`
  begins at that tag.

Not breaking: no command, gate, test or shipped file reads `defects/`.

Out of scope: the repair. The shared spacing rule's text and ETHOS's rule both say a block follows
the paragraph that introduces it directly, while the same text says native formatter output
defines the canonical layout; which side gives way for a loose item is the shared rules' owner's
decision first, then a Change of its own.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes, so the Change sets `skip_specs`.

## Impact

- `defects/`: one entry added.
- `CHANGELOG.md`: one line under Unreleased, Changed.
