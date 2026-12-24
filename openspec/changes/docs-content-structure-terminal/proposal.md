# Proposal

## Why

The owner agreed on 2026-12-16 (D-167) to the terminal state of the documentation system and
added that decision records must follow one closed content structure, while other documents
unify what can be unified without turning an article into a fill-in form. Two halves of that
state are still unwritten:

- Decision-record form is checked only for records in force. A superseded or deprecated record
  is exempt, its Consequences section need not say which record replaced it, field-level content
  contracts (Decision and Alternatives Rejected carry list items, Evidence and Revisit names a
  path or link) are not checked, and `date` is not required.
- Other documents have no checked structure at all: no requirement that a page has one H1, ends
  with `## Related`, or is linked from its directory README.

Measured on 2026-12-16 across 12 governed repositories (583 pages, 113 decision records):
Related closes 26 pages, 12 superseded records lack the five sections, `date` is present on 36
of 113 records, 47 pages carry fields no reader uses, 8 pages write `Status:`/`Date:` in capitals.
The counts are re-measured before migration.

## What Changes

Two layers, as the owner set them:

- Enforced by a gate: every decision record, in force or not, keeps the five sections and states
  in Consequences which record replaced it; each section's content contract is checked; `date`
  is required; every page has one H1, ends with `## Related` rendered from its `relations`
  (`None.` when there are none), and every directory README links to every page in that
  directory.
- A written convention, not machine-checked: a suggested section order for each documentation
  role, cited as a writing contract.

Migration of the governed repositories follows the gate as a report first, then refusal, as the
existing documentation rules do.

Open for the owner, to settle when this Change starts: how historical numbering gaps are
treated (the gaps in di-effect and in ETHOS's records), and which language is primary for
symphron's bilingual documents.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`repository-governance` (the documentation registry's form checks and the writing contract).
`skip_specs: true` while this is a draft.

## Impact

The documentation form checks and their tests, the documentation contract page for the written
convention, and the governed repositories' pages and decision records. No page's meaning
changes; only its form and its links.
