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

## 4. The fix round's second review

- [x] 4.1 Answer the ten findings of the delta review `fea8a7863..5667474e3`: one top-level
  predicate (`ethos.adapters.repo.git_attributes.is_repository_top`) for the audit and the registry
  gate, the
  observation's fallback stated for every failure it covers, the double's `NoReturn`, the head's
  width read from the formatter's own config with a wrapping assertion, the shared repository
  builder, the console's resolved root saved and restored around each in-process entry run, the
  positive marks path at the top level, and the bound readers' result outside a worktree. The two
  findings that read `except OSError, ValueError, ...` as a syntax error are answered, not changed:
  the repository's Python 3.14 admits the parentheses-free form (PEP 758), and the module imports
  there. Verify: the touched test files pass under `.config/checks/pytest/pytest.toml`, and ruff
  check and format pass under `.config/checks/ruff/ruff.toml`.
- [x] 4.2 Answer the four findings of the model review of `fea8a7863..ce98c952b`: the top-level
  predicate reuses `repository_root` instead of repeating the rev-parse and resolve pair, the two
  in-process entry tests share the console's new `resolved_root_bound` scope instead of the private
  ContextVar, the entry test with a given root builds that root with the shared repository builder,
  and a real repository proves the length exemption end to end (a registered page over the ceiling
  blocks unmarked and drops that gap once the worktree marks it generated). Verify: the three test
  files pass under `.config/checks/pytest/pytest.toml`; ruff check and format pass under
  `.config/checks/ruff/ruff.toml`.

## 5. The refreshed base's review

- [x] 5.1 Answer the eight findings of the model review `6903eb095..2190e71f5`: the docs-registry
  report asks the top question once and never passes `None` to the seam; `GitExecutionError` is
  named in the bound reader's fallback; the page-commit read is captured so an untracked page
  reports its message; the docs-registry stub test becomes an end-to-end top-level counterpart; the
  carrier's `pythonpath` list is constrained by its own test; the remaining status-audit stub test
  is the one whose subject has no end-to-end route; and the schema instance's docs report receives
  the same bound marks as the other two readers. Verify: `tests/unit/application/
  test_docs_registry.py`, `tests/unit/domain/test_status_audit.py`,
  `tests/unit/adapters/repo/test_git_attributes.py`, `tests/architecture/test_command_reference.py`,
  `tests/architecture/test_pytest_configuration.py` and `tests/architecture/
  test_repository_hygiene.py` pass under `.config/checks/pytest/pytest.toml`, and ruff check passes
  under `.config/checks/ruff/ruff.toml`.

## 6. The second review of the same range

- [x] 6.1 Answer the eight findings of the model review `6903eb095..d2183f8a2`: the schemas provider
  receives the bound marks through `_provider_report`, as `retained_origins` already did, and
  `bound_received_paths` defaults to the tracked pages so that set has one owner; `provider.schemas`
  declares `.gitattributes` among its inputs; `resolved_root_bound` stores its root resolved; the
  caught set is narrowed to `OSError`, `ValueError` and `SubprocessError`; the audit test asserts
  `received_documents` and that no `write_admission_gaps` key is passed; the carrier test requires
  the source entry whenever it declares any entry; and a marked page over the ceiling is stated,
  before and after, in the design. The `git-unavailable` case is kept: it reaches the fallback,
  measured. Verify: the four touched unit test files and
  `tests/architecture/test_pytest_configuration.py` pass under `.config/checks/pytest/pytest.toml`,
  and ruff check and format pass under `.config/checks/ruff/ruff.toml`.

## 7. The third review of the same range

- [x] 7.1 Answer the seven findings of the model review `6903eb095..24a741512`: the page set and its
  marks are required parameters of `schema_validation_report`, threaded into the docs report inside
  `instances`, so the audit, the docs-registry gate and the schema instance judge one set; the
  router binds `tracked_documents`; `tools/ci/sessions.py:schemas()` passes both from the same
  owners; the carrier test requires the exact declared entry set while the key exists; the audit
  test reads marks from a real repository and shows both the unmarked and the marked answer; and
  the rendering test asserts the absence of a carriage return, where the LF choice is observable.
  Verify: the seven touched test files pass under `.config/checks/pytest/pytest.toml`, and ruff
  check and format pass under `.config/checks/ruff/ruff.toml`.
