# Proposal

## Why

The paradigm has declared the seven documentation role homes and, since DR-0044, the table from
each document role to its home; its `[documents]` comment still says no gate enforces them, and the
docs registry records the check as planned after 0.2.0. A governed repository can therefore keep a
page in a first-level directory its role does not own and still pass. The adopter `web-ingest-gate`
kept a `docs/start` directory of how-to pages and a reference page under `docs/architecture/`;
`ethos status` reported a pass with no gap, while the adopter's own documentation gate had
hardcoded a different canonical list. ETHOS certified a layout that contradicts its own declared
table.

## What Changes

- The repository paradigm gains one obligation, `document-role-home`. Every governed page under a
  documentation root whose declared role has a home is compared with that home through its
  first-level directory, and a page elsewhere is reported with its role and the expected home.
- Attached roles (`index`, `template`, `history`) are not compared. A page whose path the
  declaration names (a required document, the design owner, a reader page or a projection) keeps
  that path, and a role that a repository's taxonomy adds with no declared home is not compared.
- The obligation reports before it refuses, as DR-0027's order and the paradigm's `reporting` list
  require: its first release names each gap under the reported gaps, and a release after one that
  reported it refuses the remaining ones with their repair.
- The docs registry's role-home passage and the repository-paradigm specification state what the
  check reads and reports, in place of their statements that no gate reads the table yet.

Not breaking: no repository's verdict changes when the check lands, and a violating page appears as
a reported gap with its repair.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: a new requirement states that the documentation check reads the declared
  role homes and role table, and which pages it reports outside them.

## Impact

- Affected code: `src/ethos/repository/paradigm/documents.py` (the documentation obligations),
  `src/ethos/contracts/paradigm/paradigm.toml` (the `reporting` list and the `[documents]` comment),
  `docs/governance/docs-registry.md`, the repository-paradigm specification and the documents test.
- Affected results: `ethos status`, `ethos prove` and `ethos audit` reports for every adopted
  repository gain one reported gap per page outside its role's home. No API, schema or dependency
  changes.
- Out of scope: moving another repository's pages; judging a language variant below the first level;
  reporting a first-level directory that holds only attached pages; and refusing a gap in the
  release that reports it.
