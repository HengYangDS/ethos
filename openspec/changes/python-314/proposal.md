# Proposal

## Why

The owner set ETHOS's own interpreter line on 2026-12-05: 3.12 and 3.13 leave, the supported line
is `>=3.14,<3.15`, the new line uses Python 3.14's features, and ETHOS does not constrain the
Python version of the repositories it manages. Today `pyproject.toml` declares `>=3.12,<3.15`; the
release suite repeats itself on Linux x64 at 3.12 and 3.13 for interpreters the product will no
longer run on; and 940 modules under `src/`, `tests/` and `tools/` still open with
`from __future__ import annotations`, which 3.14's lazy annotations (PEP 649/749) make redundant.

The same landing answers the paradigm defect the di-effect adopter met on beta.13:
`_owner_file_gaps` refuses a path that already sits at its tool's canonical carrier, so the
strongest form of the rule — the carrier file in its canonical place — fails it. It rides here
because the adopter's re-check point is this release, and one landing carries one proof.

## What Changes

- `pyproject.toml` declares `requires-python = ">=3.14,<3.15"`; `uv.lock` re-resolves under it.
- `.config/ci/pipeline.cue` declares one conformance leg per platform and one suite leg, all at
  Python 3.14, and drops the tier selection and the two Linux x64 suite rows for 3.12 and 3.13;
  both provider projections are regenerated from that owner.
- `.config/checks/ruff/ruff.toml` targets `py314`. The paradigm's declared defaults stay as they
  are: `target-version = "py312"` there fills only a setting a repository leaves absent, and a
  repository's own declaration overrides it.
- That carrier also ships as the common Ruff settings, so the format check and the pre-commit
  hook now lay a repository's Python out at the repository's own target, and at the paradigm's
  declared default where the repository declares none. ETHOS's `py314` decides no other
  repository's layout.
- `from __future__ import annotations` leaves the 940 modules that carry it.
- The Ruff carrier exempts the `application`, `contracts` and `surface` layers and the
  `NativeEffect` module from the typing-only-import rules: their annotations are read at runtime,
  so their imports stay where they were. `tests/architecture/test_runtime_annotations.py`
  requires every Pydantic model and module-level type adapter to build its schema.
- The gate router reads a provider's signature as forward references, so a provider that
  annotates with a name imported only for type checking still runs.
- The fixture repositories seed their formatter carriers at the paradigm's declared defaults
  instead of copying ETHOS's own carrier values.
- `itertools.batched` replaces the two hand-built chunk loops.
- `_owner_file_gaps` admits a path that is its own canonical carrier, with a regression test.
- `CHANGELOG.md` records the move under the unreleased section.

For managed repositories: the paradigm keeps taking each repository's own `requires-python` and
Ruff target, the format check follows the repository's target, and the Python library starter
still scaffolds at `>=3.12`; the fixtures that declare `>=3.12` stay and prove it. One path is not
kept: the observer that a native attempt supplies for a Python runtime report is the product
wheel (quality, "A native attempt supplies its own observer"), so from this Change on it installs
only into a session that runs Python 3.14. `openai-responses-proxy` is the one governed repository
that declares such reports, on sessions at 3.12, 3.13 and 3.14. This Change does not alter that
requirement; the design's open question holds it. Breaking for consumers of the ETHOS
distribution: they install and run it under Python 3.14 from this release on, which the owner
chose.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`quality`: "Hosted host conformance runs in declared tiers" restates its legs as both platforms at
the one supported Python version, because the full matrix and the push tier now coincide; "One
aggregate check reports the per-push jobs" names its failing leg at Python 3.14; "Suite legs
repeat the test suite once for a release" restates the single Linux x64 leg that remains; and "A
suite leg records coverage and decides no floor" states its interpreter scenario without a version
that no leg has any more.

`repository-paradigm`: "Configured formatters share one width" renders a repository's Python at
the repository's own target in every case, and at the paradigm's declared default where the
repository declares none.

## Impact

`pyproject.toml`, `uv.lock`, `.config/checks/ruff/ruff.toml`, `.config/ci/pipeline.cue`,
`.github/workflows/ci.yml`, `.gitlab-ci.yml`, 940 modules under `src/`, `tests/` and `tools/`,
`src/ethos/repository/paradigm/report.py` with its unit tests,
`src/ethos/adapters/gates/formatting.py`, `src/ethos/adapters/gates/format_checks.py` and
`src/ethos/adapters/gates/python_target.py` with `tests/unit/adapters/gates/test_python_target.py`,
`src/ethos/adapters/repo/hook/admission.py` with `tests/unit/adapters/repo/hook/test_execution.py`,
`src/ethos/adapters/gates/verification.py`,
`tests/support/governed_repository.py`, `tests/architecture/test_runtime_annotations.py`,
`tests/architecture/ci/test_suite_legs.py`, `tests/architecture/ci/test_hosted_economy.py`,
`tests/architecture/test_ci_provider_projections.py`,
`tests/unit/ci/delivery/test_release_publication.py`,
`docs/research/foundations/verification.md`, `docs/guides/release-and-publication.md`,
`CHANGELOG.md`, and this Change. The release head moves, so the beta.14 release-day records are
created fresh at this Change's landing, pulled forward from 2026-12-12.
