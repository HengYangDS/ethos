## ADDED Requirements

### Requirement: A changelog preamble links no versioned format page

A governed changelog's preamble, the text before its first entry heading, SHALL carry the one
sentence ETHOS declares, naming Keep a Changelog and Semantic Versioning with unversioned links,
and SHALL link no versioned Keep a Changelog or Semantic Versioning page. Local sentences around it
SHALL remain allowed. Released entries SHALL stay as written; the rule judges the preamble alone.

#### Scenario: A preamble links a versioned page

- **WHEN** a governed changelog's preamble links a versioned Keep a Changelog or Semantic Versioning
  page
- **THEN** the paradigm reports the preamble gap
- **AND** its repair names the sentence ETHOS declares

#### Scenario: A preamble carries no sentence naming both conventions

- **WHEN** a governed changelog's preamble does not carry the declared sentence after whitespace
  normalization
- **THEN** the paradigm reports the preamble gap

#### Scenario: A compliant preamble keeps its local sentences

- **WHEN** a governed changelog's preamble carries the declared sentence and further sentences
  about that repository's own release rules
- **THEN** the paradigm reports no preamble gap

#### Scenario: A formed repository carries the blueprint

- **WHEN** `ethos adopt create` forms a repository under the product profile
- **THEN** the changelog it writes holds the declared sentence and an `[Unreleased]` section
- **AND** the formed repository reports no preamble gap

## MODIFIED Requirements

### Requirement: Governed repositories keep a version identity

Every governed repository SHALL keep `VERSION` as its only version source and `CHANGELOG.md` in
the Keep a Changelog form that ETHOS declares, with an `[Unreleased]` section and bracketed version
headings. A root `package.json` `version` or `pyproject.toml` `project.version` equal to `VERSION`
SHALL count as its projection. No repair SHALL choose a version; the license grant SHALL stay a
duty of released repositories.

#### Scenario: A second version source exists

- **WHEN** a governed repository keeps a literal version in `package.json` that differs from
  `VERSION`
- **THEN** the paradigm reports two version sources.

#### Scenario: The Python manifest projects VERSION

- **WHEN** a governed repository's `pyproject.toml` declares the `project.version` that `VERSION`
  holds
- **THEN** the paradigm reports no version-source gap
- **AND** a different literal version reports two version sources.

#### Scenario: The npm manifest projects VERSION

- **WHEN** a governed repository's root `package.json` declares the version that `VERSION` holds
- **THEN** the paradigm reports no version-source gap
- **AND** the same manifest without `VERSION` reports the missing source once, naming its version.

#### Scenario: An absent changelog is repaired with the blueprint

- **WHEN** a governed repository tracks no `CHANGELOG.md`
- **THEN** the paradigm's repair seeds the blueprint: title, the declared sentence and an
  `[Unreleased]` section
- **AND** the repaired repository reports no preamble gap

#### Scenario: A version heading is unbracketed

- **WHEN** `CHANGELOG.md` contains `## 1.2.0 - 2026-10-14`
- **THEN** the paradigm reports a non-standard version heading.

#### Scenario: An untagged repository has no version

- **WHEN** a governed repository declares no release tags and tracks no `VERSION`
- **THEN** the paradigm reports the missing version source
- **AND** it reports no license gap for a missing `LICENSE`
