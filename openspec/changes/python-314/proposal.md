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
- `.config/ci/pipeline.cue` carries one Python in its matrix (`["3.14"]`) and drops the two Linux
  x64 rows for 3.12 and 3.13; both provider projections are regenerated from that owner.
- `.config/checks/ruff/ruff.toml` targets `py314`. The paradigm's declared defaults stay as they
  are: `target-version = "py312"` there fills only a setting a repository leaves absent, and a
  repository's own declaration overrides it, so managed repositories keep their versions.
- `from __future__ import annotations` leaves the 940 modules that carry it.
- The Python library starter scaffolds a new repository at `>=3.14`; a managed repository's own
  declaration is still taken as it stands.
- `itertools.batched` replaces the two hand-built chunk loops.
- `_owner_file_gaps` admits a path that is its own canonical carrier, with a regression test.
- `CHANGELOG.md` records the move under the unreleased section.

Not breaking for managed repositories: the paradigm keeps taking each repository's own
`requires-python` and ruff target; the fixtures that declare `>=3.12` stay and prove it. Breaking
for consumers of the ETHOS distribution: they install and run it under Python 3.14 from this
release on, which the owner chose.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`quality`: "Hosted host conformance runs in declared tiers" restates its legs as both platforms at
the one supported Python version, because the full matrix and the push tier now coincide; "One
aggregate check reports the per-push jobs" names its failing leg at Python 3.14; and "Suite legs
repeat the test suite once for a release" restates the single Linux x64 leg that remains.

## Impact

`pyproject.toml`, `uv.lock`, `.config/checks/ruff/ruff.toml`, `.config/ci/pipeline.cue`,
`.github/workflows/ci.yml`, `.gitlab-ci.yml`, 940 modules under `src/`, `tests/` and `tools/`,
`src/ethos/repository/paradigm/report.py` with its unit tests,
`tests/architecture/ci/test_suite_legs.py`, `tests/architecture/ci/test_hosted_economy.py`,
`docs/research/foundations/verification.md`, `docs/guides/release-and-publication.md`,
`CHANGELOG.md`, and this Change. The release head moves, so the beta.14 release-day records are
created fresh at this Change's landing, pulled forward from 2026-12-12.
