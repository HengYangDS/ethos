## MODIFIED Requirements

### Requirement: The binding uses only ETHOS-defined files

The tracked `.ethos/` binding SHALL contain only `profile.toml`, `workspace.toml`, `release.toml`,
`rules.toml` and `templates.toml`. A repository SHALL declare its own proof gates in `profile.toml`
or in the gate registry file its profile names, and receives the shared obligations its facts
select. `workspace.toml` SHALL declare only `[commit_policy]`, and a repository that declares none
SHALL NOT track it.

#### Scenario: A legacy binding file is tracked

- **WHEN** `.ethos/assistants.toml`, `.ethos/project.toml` or `.ethos/gates.toml` is tracked
- **THEN** the paradigm reports a binding file outside the ETHOS schema set.

#### Scenario: A profile names its own gate registry

- **WHEN** a profile names a tracked registry file outside `.ethos/`, such as
  `system/repository-gates.toml`
- **THEN** the repository's proof gates are that file's gates plus the shared obligations its facts
  select
- **AND** the registry's path does not change which shared obligations apply

#### Scenario: A workspace declares a table no reader consults

- **WHEN** `.ethos/workspace.toml` declares `[[package]]`
- **THEN** the paradigm reports the table and the repair deletes it.

#### Scenario: A workspace binding declares nothing else

- **WHEN** `.ethos/workspace.toml` declares only `[branch_roles]` with `release_mirror =
"independent"`
- **THEN** the repair deletes `.ethos/workspace.toml`.

## ADDED Requirements

### Requirement: ETHOS ships one default forge template set

ETHOS SHALL ship one default template set: GitHub `.github/PULL_REQUEST_TEMPLATE.md`,
`.github/ISSUE_TEMPLATE/bug_report.yml`, `feature_request.yml`, `task.yml`, `config.yml`;
GitLab `.gitlab/merge_request_templates/Default.md`, `.gitlab/issue_templates/Bug.md`,
`Feature.md`, `Task.md`. A repository SHALL receive the files of each forge its publication
peers name, carrying the default set's provenance marker. Default issue forms SHALL declare
no labels. The obligation SHALL be reporting.

#### Scenario: A repository with both forge peers receives the default set

- **WHEN** a repository's publication peers name GitHub and GitLab
- **THEN** the paradigm expects every default file of both forges, each carrying the
  provenance marker
- **AND** reports no gap when each holds the shipped default.

#### Scenario: A repository with one forge peer receives that forge's files only

- **WHEN** a repository's publication peers name only GitLab
- **THEN** the paradigm expects only the GitLab default files
- **AND** reports no gap for the absent GitHub files.

#### Scenario: A repository with no forge peer receives no template

- **WHEN** no publication peer names a forge
- **THEN** the paradigm expects no template file and reports no gap.

#### Scenario: Default issue forms declare no labels

- **WHEN** the shipped issue forms are read
- **THEN** none declares `labels`.

### Requirement: The GitLab issue templates mirror the GitHub issue forms

An issue kind SHALL have one source, its GitHub issue form, and its GitLab Markdown template
SHALL be its mirror: the same field headings in the same order, each field's hint as an HTML
comment, and a required checkbox as a checklist item. The pull request and merge request
templates SHALL be one Markdown text on both forges. GitLab SHALL have no issue `Default.md`.
The GitHub chooser SHALL disable blank issues and link security reporting and discussions.

#### Scenario: A default issue kind mirrors its form on GitLab

- **WHEN** the GitHub form and the GitLab Markdown template of a default issue kind are
  compared
- **THEN** the GitLab headings are the form's field labels in the same order
- **AND** each hint is an HTML comment and each required checkbox a checklist item.

#### Scenario: The change template is one text on both forges

- **WHEN** the GitHub pull request template and the GitLab merge request template are compared
- **THEN** both hold the same Markdown text.

#### Scenario: The GitHub chooser is GitHub-only

- **WHEN** the default set is materialised for a repository with both forge peers
- **THEN** `config.yml` is written on GitHub and no chooser file exists on GitLab.

### Requirement: A default template carries a provenance marker and an unmarked file is the repository's own

The first line of a Markdown default template SHALL be `<!-- ethos:template default v1 -->`
and of a YAML issue form `# ethos:template default v1`, naming the default set version. For
a kind whose choice is `default`, a missing marked file, or a marked file differing from the
shipped default, SHALL be reported and restored to the shipped default. A file at a default
template path without the marker SHALL be the repository's own: ETHOS SHALL NOT overwrite it.

#### Scenario: A missing default file is restored

- **WHEN** a repository with the kind's forge peer lacks a default template file
- **THEN** the paradigm reports the gap
- **AND** the repair writes the shipped default with its marker.

#### Scenario: An altered marked default is restored

- **WHEN** a marked default file differs from the shipped default
- **THEN** the paradigm reports the gap
- **AND** the repair restores the shipped default.

#### Scenario: An unmarked file is the repository's own

- **WHEN** a default template path holds a file without the marker
- **THEN** the paradigm never overwrites it
- **AND** reports no gap for the kind.

### Requirement: A repository declares a template choice in `.ethos/templates.toml`

`.ethos/templates.toml` SHALL declare a `[templates]` table mapping a template kind to
`default`, `own` or `none`; an undeclared kind SHALL be `default`. `default` expects the
shipped default with its marker. `own` leaves the file to the repository, written by nobody
else. `none` writes no file and removes a marked default. An unmarked file at a default path
SHALL be read as `own`.

#### Scenario: A kind declared own is never written

- **WHEN** `.ethos/templates.toml` declares `bug = "own"` under `[templates]` and the
  repository holds its own bug template
- **THEN** the paradigm reports no gap for the kind and writes no file.

#### Scenario: A kind declared none removes the marked default

- **WHEN** `.ethos/templates.toml` declares `feature = "none"` under `[templates]` and a
  marked default exists at the path
- **THEN** the paradigm reports the gap and the repair removes that file.

#### Scenario: An undeclared kind is default

- **WHEN** `.ethos/templates.toml` declares no entry for a kind
- **THEN** the kind is `default`.

#### Scenario: An unmarked file is read as own

- **WHEN** a default path holds an unmarked file and the kind is undeclared
- **THEN** the kind is read as `own` and the file is never overwritten.
