# Tasks

## 1. Spec-free acceptance follows the schema

- [x] 1.1 `_spec_free_acceptance` accepts the `done` artifacts of the official status payload (with `specs` allowed as `skipped`) and emits `openspec:specs:skipped` only when a `specs` artifact is skipped. Evidence: `src/ethos/adapters/openspec/commitment.py`; unit tests for a schema without tasks and four failure faults in `tests/unit/adapters/openspec/test_commitment_compilation.py`.
- [x] 1.2 `_spec_free_artifact_digests` reads the metadata and each done artifact at its official `artifactPaths` output path and refuses an absent, absolute, globbing or escaping path. Evidence: the path unit test in `tests/unit/adapters/openspec/test_spec_free_commitment.py`.

## 2. Verification

- [x] 2.1 A real official CLI compiles acceptance for a planning-draft schema without tasks (`test_load_commitment_compiles_a_schema_without_tasks`), and the spec-free spec-driven tests stay green (44 passed across `test_commitment_compilation.py` and `test_spec_free_commitment.py`).
- [x] 2.2 The governing requirement states the schema-declared artifact rule. Evidence: `specs/repository-governance/spec.md` in this Change; `openspec validate planning-draft-acceptance --strict` passes.
