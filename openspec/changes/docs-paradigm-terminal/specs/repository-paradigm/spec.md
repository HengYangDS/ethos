## ADDED Requirements

### Requirement: The paradigm declares the decision fields

The paradigm's `[documents]` table SHALL declare the fields a decision record carries beside the
metadata fields, in the order its front matter writes them. The declaration SHALL keep
`decision_id` and `decision_status`, which the docs registry and the decision validator read by
name, and `date`, which the record form reads, and SHALL NOT repeat a field or name a
metadata field.

#### Scenario: The decision fields are declared

- **WHEN** the paradigm is loaded
- **THEN** its decision fields are `decision_id`, `decision_status` and `date`, in that order
- **AND** the docs registry and the decision validator judge a record as before

#### Scenario: A declaration that drops a read decision field does not load

- **WHEN** the declared decision fields omit `decision_id`, `decision_status` or `date`, repeat a
  field, or name a metadata field
- **THEN** the paradigm refuses to load

### Requirement: A page's front matter holds only the declared keys

The paradigm report SHALL report, as the reporting obligation `document-metadata-keys`, a page under
the docs root whose front matter holds a key that is neither a declared metadata field nor, on a
decision record, a declared decision field, or whose declared keys are not in the declared order
with `relations` last. The gap SHALL name the page and the keys to remove or the order to write, and
SHALL change no verdict.

#### Scenario: A page carries a key the paradigm does not declare

- **WHEN** a page's front matter holds `owner`, or a capitalised `Status`, beside the declared
  fields
- **THEN** the report names the page under `document-metadata-keys` with a repair that removes the
  key
- **AND** the verdict stays `pass`

#### Scenario: A decision record carries the decision fields

- **WHEN** a decision record holds `decision_id`, `decision_status` and `date` in the declared order
- **THEN** no `document-metadata-keys` gap names it
- **AND** a page whose role is not `decision` that holds `date` is named

#### Scenario: A record is the role's page or a numbered record's name

- **WHEN** a page declares `role: decision` under a name that is not `dr-NNNN-<topic>.md`
- **THEN** no `document-metadata-keys` gap names it, and the docs registry requires the
  record's name
- **AND** a page whose name is a numbered record's — `adr-3-x.md` or `DR-0004-storage.md` as well
  as a grammar name — keeps its decision fields whatever its role says
- **AND** a page that neither declares `role: decision` nor bears a numbered record's name,
  holding `date`, is named by `document-metadata-keys`

#### Scenario: The keys are out of order

- **WHEN** a record's front matter writes `relations` before `decision_id`
- **THEN** the report names the page with a repair that states the declared order

#### Scenario: A page without readable front matter

- **WHEN** a page has no front matter, or front matter that does not parse
- **THEN** no `document-metadata-keys` gap names it, and the obligations that already read it name
  it

#### Scenario: A page opens with a byte-order mark

- **WHEN** a page's file opens with a UTF-8 byte-order mark before its front matter
- **THEN** the docs registry, docs health and design integrity read the metadata its author wrote,
  and the report judges its keys like any page's
- **AND** the paradigm repair edits such a page as it edits any other, and the written page still
  opens with the mark

### Requirement: The decisions directory follows the decision-record form

The paradigm report SHALL report, as the reporting obligation `decision-record-form`, each deviation
of a repository's decisions directory from the Docs Registry's form that its front matter and file
name do not already show. Each gap SHALL name its record or path with a repair, and SHALL change no
verdict.

#### Scenario: A record's role is not decision

- **WHEN** a record-named page in the decisions directory does not declare `role: decision`
- **THEN** the report names it under `decision-record-form` with a repair that writes the role and,
  where they are absent, the `decision_id` of its number and `decision_status`

#### Scenario: A record lacks its date or writes it in the body

- **WHEN** a record has no `date`, a `date` that is not a `YYYY-MM-DD` day, or a body line that
  begins with `Status:` or `Date:`
- **THEN** the report names the record under `decision-record-form` with the edit that moves the
  value into the front matter or writes the day

#### Scenario: A body line in a code block is an example

- **WHEN** a record's body holds a `Status:` or `Date:` line inside a fenced or indented code block
- **THEN** no `decision-record-form` gap names it
- **AND** a page with a departing state whose body holds a `Status:` line inside such a block keeps
  the example as written under the departing-state repair

#### Scenario: The directory holds something other than its records and README

- **WHEN** the decisions directory holds a second index page, a template or a subdirectory
- **THEN** the report names each path with a repair: a record-named file below the directory moves
  to it, a direct child that is not a record is removed or renamed to a record's name, and any
  other path below the directory is removed

#### Scenario: A number has no index row

- **WHEN** a number from 1 to the highest record number has no row whose first cell begins with
  `DR-NNNN` in the README's table
- **THEN** the report names the README and that number with a repair that adds the row and, for a
  number without a file, says why
- **AND** a number named only in a later cell of another row does not count as its row

#### Scenario: A conforming directory

- **WHEN** every record has its date in its front matter, no body status or date line, the directory
  holds only records and its README, and the README has a row for every number
- **THEN** no `decision-record-form` gap is reported
