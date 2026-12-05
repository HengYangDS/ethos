# Tasks

## 1. Declare the boundary

- [x] 1.1 State in the `[openspec.rules]` comment what ETHOS proves about the declared rules
      (consistent and parseable: each artifact's rules begin with the common prefix and hold text
      items only; the native validator keeps the structure legal) and what it does not (that an
      author loads the instructions; the prose's quality). Done when `paradigm.toml` loads its
      declared rules and the comment states both sides.
- [x] 1.2 Restate the requirement in `repository-paradigm`. Done when
      `openspec validate openspec-rules-effect --strict` passes.

## 2. Point the writer

- [x] 2.1 Add one sentence to ETHOS's own `AGENTS.md`: before writing a Change artifact, run
      `openspec instructions <artifact> --change <change>` and write to its instructions. Done when
      the sentence sits in the entry's local section, Prettier accepts the file, and `ethos status`
      reports no `agents-entry` gap for ETHOS.

## 3. Close

- [x] 3.1 Record the change in `CHANGELOG.md` under `[Unreleased]`. Done when the release cut moves
      it into its dated section.

## Workflow follow-up

- Each governed repository adds the pointer in its own Change. If a later measurement shows authors
  still do not run the command, the pointer is withdrawn and this obligation is restated as
  documentary.
