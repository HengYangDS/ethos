# Proposal

## Why

Three earlier Changes moved the documentation vocabularies into the repository paradigm's
`[documents]` table and left their prose to this step: `documentation-declaration` declared the
metadata fields, the roles and the seven first-level role homes, and `document-navigation-and-states`
made page state the lifecycle (`canonical`, `archived`) with the old values departing by report.
The pages that explain these vocabularies still say what was true before:

- The Docs Registry tells agents to distinguish "canonical truth, active workflow notes, planned
  material, experimental material, and archived history", the six-state vocabulary that left on
  2026-12-12.
- It says the registry owns the role and state vocabulary, while the paradigm now declares their
  values.
- It says an adopter organizes its documentation by its own subject domains, and that ETHOS's
  documentation shape is not an adopter contract, with no word of the first level that the owner
  fixed fleet-wide on 2026-12-10 (the seven role-home names). The documentation root says the same
  of ETHOS's shape, and DR-0027 still says that the names of a layout stay with each repository.
- No page states the owner's direction of 2026-11-23 that language variants are parallel.

## What Changes

- The Docs Registry gains one section on page state, role homes and language variants, and its
  stale sentences are corrected: the state list, the reader floor's states, the ownership of the
  vocabularies, the history carrier, and the portability boundary's sentences on an adopter's own
  structure and on ETHOS's shape.
- The documentation root replaces its two tables of ETHOS's own shape and its sentence that the
  shape binds no adopter with the role homes, ETHOS's pages in them and the three directories
  outside them.
- A new decision record, DR-0042, records the owner's decision of 2026-12-10 on the seven role
  homes and updates DR-0027, whose affected passages are marked; the decisions index gains its
  row.
- The Product Design Contract's documentation paragraph names the vocabularies among what the Docs
  Registry owns and the paradigm as the declarer of their values.
- No product code, declared value, check or verdict changes. No gate reads the role homes or the
  language rule yet; the pages say so.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: the repository-paradigm specification already declares the role homes as not yet enforced
and the vocabularies as declared values, so no requirement changes.

## Impact

`docs/README.md`, `docs/governance/docs-registry.md`, `docs/governance/product-design-contract.md`,
`docs/decisions/dr-0042-seven-role-homes.md` (new), `docs/decisions/dr-0027-common-semantic-structure.md`
(relation and five marks only) and `docs/decisions/README.md`.

Out of scope:

- A check that reads the role homes, the table from document role to role home, and the moves of
  pages: the reader belongs to a later Change after 0.2.0, and each repository moves its own pages.
- A check of the language rule.
- A table of what each document role means; see design.md.
- ETHOS's own four pages outside the seven homes, which move in a later Change of this repository.
