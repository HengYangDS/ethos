# Proposal

## Why

A planning draft — an OpenSpec Change that holds intent and whose slices are admitted as Changes
of their own — carries no tasks artifact. OpenSpec offers `skip_specs` and no `skip_tasks`, and a
project schema can declare an artifact graph without tasks. ETHOS's spec-free acceptance names
`proposal`, `design` and `tasks` literally and requires the tasks state to be `done`, and its
digest list names the four files. A schema-complete, `skip_specs: true` Change without tasks
therefore compiles no acceptance: proof refuses it with `commitment_invalid` (measured on the
filmkit drafts, 1 January 2027), and its own record cannot be updated under ETHOS.

## What Changes

- Spec-free acceptance compiles from the artifacts the selected Change's schema declares as done,
  only where the metadata declares `skip_specs: true`:
  the metadata and every done artifact, with `openspec:specs:skipped` only where the schema has a
  skipped `specs` artifact.
- Artifact digests are read from the official `artifactPaths` output paths of the done artifacts;
  an absent, absolute, globbing or escaping output path fails closed.
- A spec-driven `skip_specs: true` Change keeps the acceptance values it had.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: spec-free acceptance covers a Change whose schema declares artifacts
  other than proposal, specs, design and tasks.

## Impact

- `src/ethos/adapters/openspec/commitment.py` (`_spec_free_acceptance`,
  `_spec_free_artifact_digests`, `_projected_commitment`);
  `tests/unit/adapters/openspec/test_commitment_compilation.py`.
- No OpenSpec change; no project schema ships with ETHOS.
