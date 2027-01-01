# Design

## Context

`_spec_free_acceptance` in `src/ethos/adapters/openspec/commitment.py` compiles the Commitment of
a Change with no requirement deltas. It reads the official `openspec status --change <id> --json`
payload, requires `isComplete` and the states `proposal: done`, `specs: skipped`, `design: done`,
`tasks: done`, and emits `openspec:artifact:<name>:sha256:<digest>` for `metadata`, `proposal`,
`design` and `tasks`. `_spec_free_artifact_digests` reads those four files by literal name.

OpenSpec builds the artifact graph from the Change's schema (`openspec status` reports
`schemaName`, `artifacts` and `artifactPaths`). A project schema can declare `proposal` and
`design` only; the Change is then complete with no tasks artifact, and `skip_specs: true` still
validates. Measured with OpenSpec 2.3.0 and 2.5.0 and ETHOS 0.3.0-beta.3 on filmkit, 1 January
2027: such a Change's only proof gap is `commitment_invalid`.

## Goals / Non-Goals

**Goals:**

- A spec-free Change compiles acceptance from the artifacts its schema declares, whichever
  schema it uses.
- A spec-driven `skip_specs: true` Change compiles exactly the acceptance it compiled before.

**Non-Goals:**

- Changing OpenSpec, its schemas or its metadata keys; shipping a project schema with ETHOS.
- Admitting a Change whose declared artifacts are absent, incomplete or outside its root.

## Decisions

1. **The done artifacts come from the official status payload.** `artifacts` gives each id and
   state; an artifact is accepted as `done` or, for `specs` only, `skipped`. Any other state,
   an incomplete status, or an empty done set yields no acceptance, so the existing
   `openspec_acceptance_missing` refusal stays the single failure.
2. **`openspec:specs:skipped` is emitted only when a `specs` artifact is skipped.** A schema
   without a `specs` artifact emits no such item; the artifact set itself distinguishes it.
3. **Digests follow `artifactPaths`.** Each done artifact is read at its official `outputPath`
   below the Change root; the metadata always at `.openspec.yaml`. An output path that is
   absent, absolute, globbing or contains `..` yields no digests and so no acceptance.
4. **The task checkbox normalization stays keyed by the artifact id `tasks`.** A schema without
   that id never has checkboxes normalized.

## Risks / Trade-offs

- A new schema's artifact ids enter the acceptance set; proof binds them by digest, so changing
  an artifact's path or bytes invalidates the old commitment as before.
- The tests pin the spec-driven acceptance tuple unchanged and add a real-CLI test with a
  project schema that declares no tasks.
