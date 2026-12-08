# Proposal

## Why

The repository paradigm admits a root `LICENSE` only when its text matches one of two packaged SPDX
templates, Apache-2.0 and MIT, or when a root package manifest names the license by a `LicenseRef-`
identifier. A repository that grants any other standard license, such as CC BY 4.0, must call it a
custom license, and a repository without a package manifest cannot declare it at all. Two governed
repositories meet this today: one carries CC BY 4.0 as `LicenseRef-CC-BY-4.0`, and a documentation
repository without a manifest cannot move to CC BY 4.0. Its owner asked on 2026-12-08 that ETHOS
cure this at its own foundation rather than leave each repository a workaround.

## What Changes

- The license a repository grants is identified by its declared SPDX expression, any valid one or
  a `LicenseRef-` identifier, and no longer by matching the text of `LICENSE` against a list of
  templates. The paradigm keeps no list of licenses and does not judge the text.
- The expression is declared once: in the root `pyproject.toml` or `package.json` when either
  declares a license, otherwise as `license` in the `[release]` table of the release binding. A
  `[release]` license beside a manifest that declares one restates it and is reported for deletion;
  `package-lock.json` is checked for agreement and never declares.
- A tracked `LICENSE` must be non-empty and have a declared expression; the README must link it, as
  today; every declaring or derived place must state the same expression, as today. A missing,
  invalid or restated declaration is the new obligation `license-declaration`, which reports and
  does not block: it enters inside the 0.2.0 law freeze, and a release after 0.2.0 arms it.
- The check that a copyright notice names its holder is removed: no such check holds for every
  license, since the Apache-2.0 text keeps its holder outside the grant and the CC BY 4.0 legal code
  carries none.
- `licenses.toml`, the template digests in the paradigm contract and the template matcher are
  removed. ETHOS declares its own license, MIT, in its `pyproject.toml`.
- Requirement texts in `repository-paradigm`: the requirement "A license grant is a recognized
  standard text" is renamed "A license grant is declared" and restated; "A license grant is linked
  and consistently declared" is restated.

Not breaking: no verdict that passed turns into a refusal for a governed tree read on 2026-12-08.
A repository that tracks `LICENSE` and declares no license reports `license-declaration` until it
declares one line; four local governed repositories are in that state (aigw-cli,
architecture-publications, data-department-work-guidelines, di-effect). A repository that declares
`LicenseRef-CC-BY-4.0` keeps conforming and may declare `CC-BY-4.0` instead.

Out of scope: checking that the text of `LICENSE` is the license that is declared; several license
files for a compound expression (where PEP 639 `license-files` would later be read); the REUSE
specification's per-file licensing; any change to which license a repository chooses.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: one requirement renamed and restated, one restated.

## Impact

- Code: `src/ethos/repository/paradigm/license.py` (the declared expression and its checks),
  `src/ethos/contracts/paradigm/declaration.py` and `paradigm.toml` (the license conventions lose
  their templates; `license-declaration` is listed as reporting),
  `src/ethos/contracts/paradigm/licenses.toml` (removed),
  `src/ethos/contracts/branch/roles.py` (the `[release]` key and its reader),
  `src/ethos/repository/paradigm/release.py` (the reader named),
  `src/ethos/contracts/codes/gaps.toml` (the template gap removed).
- Tests: `tests/unit/repository/test_paradigm_license.py` rewritten for declared expressions, with
  the required and the reported gaps of each case.
- ETHOS's own `pyproject.toml` declares `license = "MIT"`; the changelog names the change.
- Governed repositories: those listed above add one declaration before the release that arms it.
