# Design

## Context

See proposal.md. Docs health reads the index ceiling from the repository's resolved paradigm
values (`src/ethos/repository/registry/docs/health.py`), so a value declared in
`.ethos/rules.toml` `[paradigm.size]`, within the paradigm bound of 500 and with a reason under
`[paradigm.size.reasons]`, already applies. The document-length paragraph of
`docs/governance/docs-registry.md` states that rule; the directory README paragraph names the
parameter only.

## Goals / Non-Goals

Goals: the directory README paragraph names the same declaration route as the document-length
paragraph.

Non-Goals: no product change, no specification change, no change to how the ceiling is counted,
and no generator for decision registers.

## Decisions

- **A documentation sentence, not a product change.** The declared-value path exists and is
  tested; only its statement at the index paragraph was missing.
- **No structure-based count.** Excluding the required decision rows from the count would change
  docs health and the specification for a bound (500 lines, about 480 records) no repository
  approaches yet.
- **No generator.** The register table is authored by hand and the ceiling does not need one.

## Risks / Trade-offs

- [A reader takes the paragraph's silence as refusal] -> the sentence names the declaration and
  the bound where the reader looks.

## Migration Plan

The sentence lands with the lane that carries this Change. A revert removes it.
