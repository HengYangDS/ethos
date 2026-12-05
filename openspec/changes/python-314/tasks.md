# Tasks

## 1. The one interpreter line

- [x] 1.1 `pyproject.toml` declares `requires-python = ">=3.14,<3.15"`, and `uv lock` re-resolves
      `uv.lock` under it; the lock's own `requires-python` header matches the manifest.
- [x] 1.2 `.config/checks/ruff/ruff.toml` targets `py314`; the ruff gate passes on the whole tree.
- [x] 1.3 `docs/research/foundations/verification.md` and `docs/guides/release-and-publication.md`
      state the one line where they stated the old range.

## 2. The CI line

- [x] 2.1 `.config/ci/pipeline.cue` declares one conformance leg per platform at `3.14`, drops the
      two Linux x64 rows for 3.12 and 3.13 and the tier expression, and its duration comment
      describes the one suite leg that remains.
- [x] 2.2 Both provider projections are regenerated from `pipeline.cue` and
      `check-templates --json` reports `verdict: pass` with both `projection_matches_source`.
      The binding names the supply image rebuilt from the lane's head, 69cbe272d.
- [x] 2.3 `tests/architecture/ci/test_suite_legs.py`,
      `tests/architecture/ci/test_hosted_economy.py`,
      `tests/architecture/test_ci_provider_projections.py` and
      `tests/unit/ci/delivery/test_release_publication.py` name the one suite leg and the one
      conformance leg per platform; those modules pass.

## 3. The specification delta

- [x] 3.1 `specs/quality/spec.md` restates "Hosted host conformance runs in declared tiers", the
      failing-leg scenario of "One aggregate check reports the per-push jobs", "Suite legs repeat
      the test suite once for a release" and the interpreter scenario of "A suite leg records
      coverage and decides no floor" at the one interpreter, and
      `specs/repository-paradigm/spec.md` restates "Configured formatters share one width";
      `openspec validate python-314 --strict` passes.

## 4. The annotation sweep

- [x] 4.1 `from __future__ import annotations` is removed from all 940 modules, and
      `rg -c '^from __future__ import annotations$' src tests tools` reports no file; the ruff,
      type and structure gates pass on the swept tree. The Ruff carrier exempts the `application`,
      `contracts` and `surface` layers and the `NativeEffect` module from the typing-only-import
      rules, and `tests/architecture/test_runtime_annotations.py` passes.
- [x] 4.2 The gate router reads a provider's signature as forward references; its regression in
      `tests/unit/adapters/gates/test_failure_containment.py` passes.

## 5. The 3.14 features the product can use

- [x] 5.1 `itertools.batched` replaces the chunk loops in
      `src/ethos/adapters/repo/git_attributes.py` and
      `src/ethos/adapters/repo/trust_anchor/verification.py`; both modules' tests pass unchanged.
- [x] 5.2 Each declined feature in design decision 6 stays declined with its measured reason
      (no code change); a later Change re-decides one only with new evidence.

## 6. The adopter defect

- [x] 6.1 A path equal to its own canonical carrier yields no owner gap through
      `paradigm_path_gaps`; the regression cites carrier-equal, carrier-elsewhere and
      foreign-file cases and passes.

## 7. The record

- [x] 7.1 `CHANGELOG.md` records the line move and the carrier fix under the unreleased section.

## 8. The format check's target

- [x] 8.1 `python_target.layout_option` gives Ruff a tree's own carrier target, else the
      paradigm's declared default, in the batch format check and the single render, and the
      pre-commit hook passes that default with the shipped settings;
      `tests/unit/adapters/gates/test_python_target.py` covers a carrier at 3.14, one below the
      shipped target, an `extend` inside the repository at each, a carrier without a target, no
      carrier, an unfollowed `extend` and another differing setting, and
      `tests/unit/adapters/repo/hook/test_execution.py` stages an except tuple without a carrier;
      both pass.
- [x] 8.2 `tests/support/governed_repository.py` seeds the fixture repositories' formatter
      carriers at the paradigm's declared defaults.

## Workflow follow-up

- beta.14 is tagged only after the owner settles the design's open question on the observer.
- beta.14 tags at this Change's landed head once its proof passes; the release-day records are
  created fresh by the release kit, pulled forward from 2026-12-12.
- After the landing, tell the di-effect session the Change name and commit so its beta.13
  re-check runs against beta.14.
