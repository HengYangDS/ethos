## RENAMED Requirements

- FROM: `### Requirement: A license grant is a recognized standard text`
- TO: `### Requirement: A license grant is declared`

## MODIFIED Requirements

### Requirement: A license grant is declared

A governed repository that tracks a root `LICENSE` SHALL keep it non-empty and SHALL declare its
license as one SPDX expression of SPDX License List or `LicenseRef-` identifiers: the `license` of
`[project]` in the root `pyproject.toml`, else of the root `package.json`, else `license` under
`[release]` in `.ethos/release.toml`, which SHALL NOT declare one beside a manifest. The
declaration SHALL be the reporting obligation `license-declaration`. The paradigm SHALL NOT judge
the text.

#### Scenario: A grant departs from its license

- **WHEN** a repository's `LICENSE` edits or retitles the MIT text, or keeps the template
  placeholder instead of a copyright holder, and its `pyproject.toml` declares `license = "MIT"`
- **THEN** no license gap is reported.

#### Scenario: A grant is not declared

- **WHEN** a repository tracks the standard MIT text and neither a root manifest nor
  `.ethos/release.toml` declares a license
- **THEN** the paradigm reports `repository_paradigm_license_declaration:LICENSE` among its
  reported gaps and not among its required gaps, and its repair names `license` in `[project]` of
  `pyproject.toml`, `license` in `package.json` and `license` under `[release]` in
  `.ethos/release.toml`.

#### Scenario: A declaration is not an SPDX expression

- **WHEN** a repository tracks `LICENSE` and `.ethos/release.toml` declares
  `license = "MIT License"` under `[release]`, or its `pyproject.toml` declares
  `license = { text = "MIT" }`
- **THEN** the paradigm reports the declaration among its reported gaps.

#### Scenario: The release binding restates a manifest's license

- **WHEN** a repository's `pyproject.toml` declares `license = "MIT"` and `.ethos/release.toml` also
  declares `license` under `[release]`
- **THEN** the paradigm reports the key in `.ethos/release.toml` among its reported gaps for
  deletion, whatever value it holds.

#### Scenario: A grant is empty

- **WHEN** a repository tracks an empty `LICENSE` and its `pyproject.toml` declares
  `license = "MIT"`
- **THEN** the paradigm reports the grant among its required gaps.

#### Scenario: A license outside the SPDX list is declared

- **WHEN** a repository's `LICENSE` holds its own proprietary terms and its `pyproject.toml`
  declares `LicenseRef-Proprietary`
- **THEN** the grant conforms, and a `package.json` that declares `MIT` is reported.

### Requirement: A license grant is linked and consistently declared

A repository that tracks a root `LICENSE` SHALL link it from its `README.md`. Every root
`pyproject.toml`, `package.json` or `package-lock.json` that states a license SHALL state the
declared expression; npm's `SEE LICENSE IN LICENSE` agrees with any declaration without being one,
and `package-lock.json` never gives the declaration. These checks SHALL apply whether or not the
repository has a package manifest.

#### Scenario: Metadata names another license

- **WHEN** a repository's `pyproject.toml` declares `MIT` and its `package.json` declares
  `Apache-2.0`
- **THEN** the paradigm reports `package.json`, while a `package-lock.json` that states `MIT`
  conforms.

#### Scenario: A grant stands without a package

- **WHEN** a documentation repository tracks the CC BY 4.0 legal code, declares
  `license = "CC-BY-4.0"` under `[release]` in `.ethos/release.toml`, has no package manifest
  and its `README.md` links `LICENSE`
- **THEN** no license gap is reported
- **AND** removing the link reports the public entry.
