# Proposal

## Why

The shared Markdown lint floor pins the emphasis marker to asterisks for `openspec/**`
(`MD049: { style: asterisk }`). A governed repository whose `openspec/**` its own Prettier owns —
the default ownership for a repository that does not declare the official OpenSpec owner — gets
underscores from the formatter, and the same gate family then refuses its own declared formatter's
output: `markdown-format` demands the formatter's bytes while `markdown-lint` rejects them
(measured through the gate's own adapter on 2026-12-13; architecture-publisher hit it in its
2026-12-12 lane proof). Prettier has no option that writes asterisks, and the shipped floor is
mandatory, so a repository cannot resolve the contradiction locally.

## What Changes

- The shipped floor's `openspec/**` override requires one emphasis style per document
  (`MD049: { style: consistent }`) instead of asterisks, and its header comment states that the
  marker follows the file's format owner.
- A regression test proves the floor accepts Prettier's underscores in an `openspec` file, still
  refuses a document that mixes both markers, and leaves an all-asterisk document passing.

Not a breaking change: every document that passed before still passes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no `quality` requirement names the emphasis style, and the change only makes the floor obey
the existing requirement that each carrier use one native formatter or validator with one tracked
configuration owner. `.openspec.yaml` therefore sets `skip_specs: true`.

## Impact

- `.config/checks/markdownlint-cli2/.markdownlint-cli2.yaml` and
  `tests/unit/adapters/gates/test_markdown_lint.py`.
- Governed repositories that declare Prettier over `openspec/**` stop failing `markdown-lint` on
  their formatter's output; ETHOS's own asterisk documents keep passing.
- The change reaches governed repositories with the next installed product; a repository cannot
  override the shipped floor.
