# Tasks: Reference Rendering Tests

## 1. Direct tests

- [x] 1.1 Add `tests/unit/cli/test_command_reference_rendering.py` with three tests: the head and
      hidden groups from `render()`, the file `main()` writes equalling `render()`, and the
      `__main__` entry writing under the root `runpy` gives it. Verify:
      `pytest tests/unit/cli/test_command_reference_rendering.py` passes, 3 tests.
- [x] 1.2 Confirm the coverage finding clears: `python -m ethos.quality.coverage` (or the precheck's
      coverage step) reports no unrun added line for `src/ethos/surface/cli/reference.py`. Verify:
      the C6 lane's next precheck ends `precheck passed`.

## 2. Change bookkeeping

- [x] 2.1 Set `skip_specs: true` in this change's `.openspec.yaml` and pass
      `openspec validate reference-rendering-tests --strict`. Verify: the command exits 0.

## 3. Independent review

- [x] 3.1 Answer every code finding of the independent review in code and tests: one guarded bound
      reader for the status and docs-registry reports, marks read only at the repository top level,
      the writer's root from `resolve_root`, nested `.gitattributes` named in the gate-input
      statements, and the hygiene test's earlier sample kept. Verify: the touched test files pass
      under `.config/checks/pytest/pytest.toml`, and ruff check and format pass under
      `.config/checks/ruff/ruff.toml`.

## 4. The fix round's second review

- [x] 4.1 Answer the ten findings of the delta review `fea8a7863..5667474e3`: one top-level
      predicate (`ethos.adapters.repo.git_attributes.is_repository_top`) for the audit and the
      registry gate, the observation's fallback stated for every failure it covers, the double's
      `NoReturn`, the head's width read from the formatter's own config with a wrapping assertion,
      the shared repository builder, the console's resolved root saved and restored around each
      in-process entry run, the positive marks path at the top level, and the bound readers' result
      outside a worktree. The two findings that read `except OSError, ValueError, ...` as a syntax
      error are answered, not changed: the repository's Python 3.14 admits the parentheses-free form
      (PEP 758), and the module imports there. Verify: the touched test files pass under
      `.config/checks/pytest/pytest.toml`, and ruff check and format pass under
      `.config/checks/ruff/ruff.toml`.
- [x] 4.2 Answer the four findings of the model review of `fea8a7863..ce98c952b`: the top-level
      predicate reuses `repository_root` instead of repeating the rev-parse and resolve pair, the
      two in-process entry tests share the console's new `resolved_root_bound` scope instead of the
      private ContextVar, the entry test with a given root builds that root with the shared
      repository builder, and a real repository proves the length exemption end to end (a registered
      page over the ceiling blocks unmarked and drops that gap once the worktree marks it
      generated). Verify: the three test files pass under `.config/checks/pytest/pytest.toml`; ruff
      check and format pass under `.config/checks/ruff/ruff.toml`.

## 5. The refreshed base's review

- [x] 5.1 Answer the eight findings of the model review `6903eb095..2190e71f5`: the docs-registry
      report asks the top question once and never passes `None` to the seam; `GitExecutionError` is
      named in the bound reader's fallback; the page-commit read is captured so an untracked page
      reports its message; the docs-registry stub test becomes an end-to-end top-level counterpart;
      the carrier's `pythonpath` list is constrained by its own test; the remaining status-audit
      stub test is the one whose subject has no end-to-end route; and the schema instance's docs
      report receives the same bound marks as the other two readers. Verify:
      `tests/unit/application/test_docs_registry.py`, `tests/unit/domain/test_status_audit.py`,
      `tests/unit/adapters/repo/test_git_attributes.py`,
      `tests/architecture/test_command_reference.py`,
      `tests/architecture/test_pytest_configuration.py` and
      `tests/architecture/test_repository_hygiene.py` pass under
      `.config/checks/pytest/pytest.toml`, and ruff check passes under
      `.config/checks/ruff/ruff.toml`.

## 6. The second review of the same range

- [x] 6.1 Answer the eight findings of the model review `6903eb095..d2183f8a2`: the schemas provider
      receives the bound marks through `_provider_report`, as `retained_origins` already did, and
      `bound_received_paths` defaults to the tracked pages so that set has one owner;
      `provider.schemas` declares `.gitattributes` among its inputs; `resolved_root_bound` stores
      its root resolved; the caught set is narrowed to `OSError`, `ValueError` and
      `SubprocessError`; the audit test asserts `received_documents` and that no
      `write_admission_gaps` key is passed; the carrier test requires the source entry whenever it
      declares any entry; and a marked page over the ceiling is stated, before and after, in the
      design. The `git-unavailable` case is kept: it reaches the fallback, measured. Verify: the
      four touched unit test files and `tests/architecture/test_pytest_configuration.py` pass under
      `.config/checks/pytest/pytest.toml`, and ruff check and format pass under
      `.config/checks/ruff/ruff.toml`. The schemas-provider bindings this task added are removed in
      8.1.

## 7. The third review of the same range

- [x] 7.1 Answer the seven findings of the model review `6903eb095..24a741512`: the page set and its
      marks are required parameters of `schema_validation_report`, threaded into the docs report
      inside `instances`, so the audit, the docs-registry gate and the schema instance judge one
      set; the router binds `tracked_documents`; `tools/ci/sessions.py:schemas()` passes both from
      the same owners; the carrier test requires the exact declared entry set while the key exists;
      the audit test reads marks from a real repository and shows both the unmarked and the marked
      answer; and the rendering test asserts the absence of a carriage return, where the LF choice
      is observable. Verify: the seven touched test files pass under
      `.config/checks/pytest/pytest.toml`, and ruff check and format pass under
      `.config/checks/ruff/ruff.toml`. The required parameters and the router, audit and session
      bindings this task added are removed in 8.1, which keeps the carried answer where it is
      observable.

## 8. The fourth review of the same range

- [x] 8.1 Answer the twenty-five findings of the model review `6903eb095..47a5bf175`. The schema
      provider's page-set and mark bindings, `schema_validation_report`'s required parameters,
      `repository_audit`'s marks parameter and the session's two reads are removed: the review
      measured that the schema instance validates shape only, so none of them could change a
      verdict, while they turned a refused observation into an empty page set and gave
      `provider.schemas` a Git refusal it did not have; decision 5 now states what decides the
      ceiling. `provider.schemas` names `pyproject.toml`, which the docs report it composes reads.
      `resolved_root_bound` loses its unused root parameter, so its docstring no longer claims the
      command's worktree-top lift. The carrier test's exact effective-ini assertion is restored in
      the repository-hygiene test, and the marked-versus-unmarked gap comparison, the derived
      ceiling, the real fail-closed audit case, `check=False` with the child's stderr,
      `alter_sys=True`, and the marked non-Markdown and untracked negative controls strengthen the
      remaining tests. Verify: the twelve touched test files pass under
      `.config/checks/pytest/pytest.toml`, and ruff check and format pass under
      `.config/checks/ruff/ruff.toml`.

## 9. The fifth review of the same range

- [x] 9.1 Answer the seven findings of the model review `6903eb095..b41aff6ad`. `bound_documents`
      answers the page set and its marks as one read — the page set counts at the top or below it,
      the marks only at the top — the docs-registry report takes both from it, and
      `bound_received_paths` takes a required list, so no unused default claims to
      own the judged set; the fallback lives in one helper. The module writer reports a refused root
      as one line on stderr with exit 1. The width test reads `printWidth` from the paradigm's
      formatter binding. The over-ceiling page is built by `padded_to` in
      `tests/support/documentation.py` at all four call sites. The read-failure case is named for
      what it reaches. Decision 5 states that a page and its mark can land in one commit. Verify:
      the seven touched test files pass under `.config/checks/pytest/pytest.toml`, and ruff check
      and format pass under `.config/checks/ruff/ruff.toml`.

## 10. The reviews of rounds 17 and 18

- [x] 10.1 Answer the findings of the model reviews `47a5bf175..b41aff6ad` (seven, two of them
      duplicates) and `b41aff6ad..318b4d861` (four). The exact `pythonpath` assertion moves to its
      own test in `test_pytest_configuration.py`; the product-audit test asserts the real report
      against the hook runtime's own gaps as a positive control; the pair's negative controls gain a
      positive control; `padded_to` refuses a carrier already over its count, and the docs-health
      case measures the written page; the writer reads a refusal's gaps through `refused_gaps`; and
      `bound_documents` states that a refused listing reads as `()`. Verify: the eight touched test
      files pass under `.config/checks/pytest/pytest.toml`, and ruff check and format pass under
      `.config/checks/ruff/ruff.toml`.

## 11. The review of round 19

- [x] 11.1 Answer the findings of the model review `318b4d861..8135e3239` (four). The docs-health
      case drops its measurement of the written page, which only repeated `padded_to`'s own count;
      the product's count of that page is asserted by the case's bounded variants. The product-audit
      test drops its check for a `write_admission_gaps` key that no report carries, and the count
      that only `padded_to` reads moves into it. Verify: the test files that call `padded_to` pass
      under `.config/checks/pytest/pytest.toml`, and ruff check and format pass under
      `.config/checks/ruff/ruff.toml`.

## 12. The exit table

- [x] 12.1 Exit the writer's refusal through the exit table's `blocked` status instead of the
      literal `1`, which `test_no_surface_module_exits_by_a_numeric_literal` refuses for every
      module under `src/ethos/surface/`. The full precheck of the archived head found it (1 of
      8,190 impacted tests). Verify: `tests/unit/surface/cli/test_exit_table.py` and
      `tests/unit/cli/test_command_reference_rendering.py` pass under
      `.config/checks/pytest/pytest.toml`.
