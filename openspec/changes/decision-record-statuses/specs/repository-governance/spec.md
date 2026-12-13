## MODIFIED Requirements

### Requirement: Minimal Decision Rationale Preservation

ETHOS SHALL admit a decision record only when its choice among alternatives, its consequences and
its revisit condition remain useful across more than one Change and the current semantic owner
cannot carry them. A record explains why; it SHALL NOT own current product behavior or workflow
state. Its positive four-digit number SHALL remain stable and SHALL NOT be reused for a different
ruling. Its semantic topic MAY change with repaired links.

#### Scenario: Historical decision material is evaluated

- **WHEN** a decision record that an earlier Change removed exists only in Git's history
- **THEN** the index of the decisions directory keeps a row for its number that names the commit
  and the path where Git holds it
- **AND** the record returns to the directory as it last was, marked, once the repository's
  engine reads the status that it then carries

#### Scenario: Decision rationale uses the minimum physical shape

- **WHEN** more than one decision rationale is retained under `docs/decisions/`
- **THEN** `dr-<four-digit-id>-<semantic-topic>.md` records remain directly navigable from
  `docs/decisions/README.md`, which explains the directory's role
- **AND** `docs/README.md` routes readers to that entrance instead of copying
  the record list
- **AND** the entrance is the index of the directory: one table with a row for each number from
  one to the highest, which holds no rule text
- **AND** the entrance is not a runtime authority, or a reason to add a template, a lifecycle
  directory, a companion page or a duplicate catalog

#### Scenario: Decision identity is missing or duplicated

- **WHEN** a `role: decision` record in the selected documentation root has no
  stable numbered filename or shares its number with another current record
- **THEN** the Docs Registry blocks that exact source or conflicting pair
- **AND** a historical retired number is never assigned to a different ruling;
  current-tree uniqueness alone does not establish that historical fact

#### Scenario: Current authority is resolved

- **WHEN** a reader opens a decision record
- **THEN** it identifies the current semantic owner
- **AND** current behavior is determined by that owner, not historical rationale

#### Scenario: Decision identity and disposition agree across native carriers

- **WHEN** the Docs Registry reads a `role: decision` document under any selected root
- **THEN** its filename, `decision_id`, and sole document-level title identify the same positive
  ruling
- **AND** `decision_status` and `state: canonical` distinguish decision disposition from document
  classification without claiming implementation acceptance or authority
- **AND** malformed metadata, duplicate identities and contradictory carriers block without mutating
  source

#### Scenario: A record carries one of the four statuses

- **WHEN** the Docs Registry reads a decision record's `decision_status`
- **THEN** it admits the statuses that the documentation paradigm declares: `accepted` and
  `rejected`, which are in force, and `superseded` and `deprecated`, which no longer govern
- **AND** a `superseded` record names its successor in `superseded_by`, and a record without it
  blocks
- **AND** any other status blocks, and `state` is `canonical` whatever the status

#### Scenario: Rationale remains distinct from an execution procedure

- **WHEN** a decision record in force is validated through the shared native documentation owner
- **THEN** its only sections are Context, Decision, Alternatives Rejected, Consequences and
  Boundary, and Evidence and Revisit, in that order, each with readable rationale
- **AND** a record that no longer governs keeps the sections it was written in, while its title,
  identity and freedom from execution content are still checked
- **AND** ordinary prose, rationale lists, quotations, tables, bare paths and evidence links remain
  valid
- **AND** task progress, code blocks, extra HTML, nested or extra headings and executable procedures
  cannot impersonate decision rationale
- **AND** syntax inspection never evaluates commands or ambient variables, preserves unresolved
  invocation ambiguity, and does not certify decision quality or current delivery
- **AND** ETHOS's own retained rationale migrates to the same form without losing alternatives,
  costs, boundaries, historical dates, evidence or revisit conditions
