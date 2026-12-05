# Design

## Context

See the [proposal](proposal.md). The facts that decide the shape, all read 2026-12-05:

- OpenSpec 2.3.0's project configuration holds `schema`, `context`, `rules`, `operations`, `store`
  and two tool settings; it has no `include` or `extends`, so the common rules can only be copies
  in each repository's `openspec/config.yaml`.
- `openspec instructions <artifact> --change <id> --json` injects that artifact's declared rules
  into the instructions it returns. A rule item that YAML parses as a mapping (an unquoted
  `key: value`) makes OpenSpec ignore the artifact's rules with a warning, so a malformed item
  silently removes the whole artifact's rules from the instructions.
- The paradigm holds 8 common rules (proposal 1, specs 2, design 2, tasks 3); the check compares a
  literal prefix, the repair inserts missing rules first, and the text is unchanged since
  2026-10-16. `openspec-rules` is an armed blocking obligation; it shipped before beta.10, which is
  why it is absent from `reporting`.
- No governed root entry or skill names the instructions step (15 roots read; ETHOS's four
  governance skills mention OpenSpec only in governance).
- The prewrite guard does not read the paradigm verdict, so a repository blocked by these gaps can
  still repair its configuration.

## Goals / Non-Goals

Goals:

- The declared method reaches the writer who is about to write an artifact.
- What ETHOS proves about the rules is stated once, where the rules are declared.

Non-Goals:

- A new check or gap. Whether an author loaded the instructions is not observable from the
  repository's files.
- Copying the rules into entries; the rules keep one source.
- Judging the prose; that stays the reviewer's.
- Editing another governed repository here.

## Decisions

1. **A pointer in ETHOS's own entry, not in the declared paragraph.**
   - **Rests on:** the declared paragraph is the fleet's operating contract and travels by the pin;
     adding a workflow step to it now would change every repository's opening on the next pin
     before the step has been tried. ETHOS's own entry is the smallest carrier that is always
     loaded.
   - **Alternatives:** the declared paragraph (moves the fleet on the next pin, for a step whose
     value is unproved); a skill (optional projection, not always loaded); a hook (a new mechanism
     for one sentence). Refused.
2. **State the boundary in the `[openspec.rules]` comment.**
   - **Rests on:** the rules' declaration is where a reader asks what ETHOS guarantees about them;
     one comment there needs no second document.
   - **Alternatives:** the spec only (a governed repository's reader does not read ETHOS's spec);
     a new document (a second carrier for one sentence). Refused.
3. **Restate the requirement in `repository-paradigm`.**
   - **Rests on:** specs are the product's contract, and the requirement currently states only the
     configuration's content.
4. **No new test.**
   - **Rests on:** the change is one sentence in a document and one comment; a test would read the
     sentence, not a behaviour. The existing tests still load the paradigm file, so a broken
     comment surface fails them.

## Risks / Trade-offs

- The pointer is a sentence a writer can skip. Whether authors run the command is unproved; a
  later sample that shows they do not withdraws the pointer and restates the obligation as
  documentary.
- The entry names the native command as it is today. If OpenSpec renames it, the sentence ages; the
  spec says "the native instructions command", and the entry carries the current form.
- Adding the pointer to ETHOS's entry does not reach other repositories until each adds it; until
  then the fleet's claim rests on review.

## Migration Plan

None: additive text. Each governed repository adds the pointer in its own Change.
