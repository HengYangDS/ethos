## MODIFIED Requirements

### Requirement: Curated release notes follow Keep a Changelog

ETHOS SHALL follow the Keep a Changelog form that its repository paradigm declares for user-facing
release notes, and a changelog preamble SHALL link no versioned Keep a Changelog or Semantic
Versioning page. Release preparation SHALL verify an exact-version entry with a valid ISO release
date and applicable change categories. Upcoming changes SHALL remain under Unreleased until
selected for explicit release.

#### Scenario: A release is prepared from Unreleased changes

- **WHEN** an exact accepted source is selected for explicit release
- **THEN** its version entry uses YYYY-MM-DD and meaningful Added, Changed, Deprecated, Removed, Fixed or Security sections
- **AND** missing, duplicate, mismatched or malformed target entries block that release
- **AND** ordinary source acceptance may retain Unreleased notes without claiming publication

#### Scenario: Historical release evidence is unavailable

- **WHEN** an earlier entry lacks a verifiable tag or publication record
- **THEN** the uncertainty remains explicit and historical content is preserved
- **AND** no tag, date or release claim is invented to make the changelog appear complete

#### Scenario: The preamble links no versioned page

- **WHEN** ETHOS's own changelog is read
- **THEN** its preamble carries the sentence the repository paradigm declares and links the two
  format pages without a version
- **AND** the format version that ETHOS follows is stated in the paradigm alone, so a later move of
  that version changes no changelog's text.
