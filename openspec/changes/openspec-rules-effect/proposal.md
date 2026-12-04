# Proposal

## Why

The paradigm declares one set of common OpenSpec rules, and the repair keeps every governed
repository's `openspec/config.yaml` beginning with them (read 2026-12-05: 14 of 15 conform;
symphron's four gaps are adoption lag at beta.11, whose adopt keeps an existing configuration).
The rules reach an authoring agent only through the native `openspec instructions <artifact>`
command: OpenSpec 2.3.0 injects each artifact's `rules` into that output (probed 2026-12-05: one
inserted rule appeared once; a rule item that parses as a mapping makes OpenSpec ignore that
artifact's rules with a warning). Nothing in the 15 governed roots' `AGENTS.md` or `CLAUDE.md`, and
no repository's skill directory, names that step; ETHOS's own entry does not either. The declared
method is therefore documentary for authors: it binds the reviewer and the reader, not the writer.

## What Changes

- ETHOS's own entry adds one sentence: before writing a Change artifact, run the native
  `openspec instructions <artifact> --change <change>` command and write to its instructions.
- The paradigm's `[openspec.rules]` comment states the boundary: ETHOS keeps the declared rules
  consistent and parseable, and the native validator keeps the structure legal; loading the
  instructions and the prose's quality are the author's and the reviewer's, and ETHOS proves
  neither.
- A workflow follow-up: each governed repository adds the same pointer in its own entry, in its own
  Change. If it proves right, a later Change may move it into the declared paragraph, which travels
  with the pin.

Not breaking: no command, schema, result or gap changes. The rule text in `openspec/config.yaml` is
unchanged; the pointer names the native command, and the boundary note is a comment.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: the common-rules requirement states where the rules take effect and what
  ETHOS does not prove.

## Impact

- Product: `src/ethos/contracts/paradigm/paradigm.toml` (comment only).
- ETHOS's own `AGENTS.md`.
- Fleet: each repository adds the pointer in its own Change; this Change does not edit another
  repository.
