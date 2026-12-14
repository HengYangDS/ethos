# Tasks: Reference Rendering Tests

## 1. Direct tests

- [x] 1.1 Add `tests/unit/cli/test_command_reference_rendering.py` with three tests: the head and
  hidden groups from `render()`, the file `main()` writes equalling `render()`, and the `__main__`
  entry writing under the root `runpy` gives it. Verify: `pytest tests/unit/cli/
  test_command_reference_rendering.py` passes, 3 tests.
- [x] 1.2 Confirm the coverage finding clears: `python -m ethos.quality.coverage` (or the precheck's
  coverage step) reports no unrun added line for `src/ethos/surface/cli/reference.py`. Verify: the
  C6 lane's next precheck ends `precheck passed`.

## 2. Change bookkeeping

- [x] 2.1 Set `skip_specs: true` in this change's `.openspec.yaml` and pass `openspec validate
  reference-rendering-tests --strict`. Verify: the command exits 0.

## 3. Independent review

- [x] 3.1 Answer every code finding of the independent review in code and tests: one guarded bound
  reader for the status and docs-registry reports, marks read only at the repository top level, the
  writer's root from `resolve_root`, nested `.gitattributes` named in the gate-input statements, and
  the hygiene test's earlier sample kept. Verify: the touched test files pass under
  `.config/checks/pytest/pytest.toml`, and ruff check and format pass under
  `.config/checks/ruff/ruff.toml`.
