# Proposal

## Why

The owner agreed on 2026-12-16 (D-167) to the terminal state of the documentation system and
added that decision records must follow one closed content structure, while other documents
unify what can be unified without turning an article into a fill-in form. Two halves of that
state are still unwritten:

- Decision-record form is checked only for records in force. A superseded or deprecated record
  is exempt: it need not keep the five sections, a superseded record need not say in Consequences
  which record replaced it, field-level content contracts (Alternatives Rejected carries a list
  or names the one realistic option and why; Evidence and Revisit names a path or link) are not
  checked, and `date` is not required.
- Other documents lack three checks: a single H1 per page, a closing `## Related` section, and a
  link from each directory README to every page in it. The documentation registry already
  requires a visible H1 for canonical and active pages (`docs_visible_title_missing`), and the
  governance spec already requires reader routes; uniqueness of the H1, `## Related` and full
  README coverage are not checked.

Measured on 2026-12-16 across 12 governed repositories (583 pages, 113 decision records):
Related closes 26 pages, 12 superseded or deprecated records lack the five sections, `date` is present on 36
of 113 records, 47 pages carry fields no reader uses, 8 pages write `Status:`/`Date:` in capitals.
The counts are re-measured before migration.

## What Changes

Two layers, as the owner set them:

- Enforced by a gate: every decision record, in force or not, keeps the five sections; a
  superseded record states in Consequences which record replaced it (deprecated has no
  successor); Alternatives Rejected carries a list or names the one realistic option and why;
  Evidence and Revisit names a path or link; `date` is required; every page has one H1, ends
  with `## Related` rendered from its `relations` (`None.` when there are none), and every
  directory README links to every page in that directory.
- A written convention, not machine-checked: a suggested section order for each documentation
  role, cited as a writing contract.

The README requirement MODIFIES the accepted requirement "A directory README is its index"
(it extends that requirement's navigation to every page of the directory); it is not a parallel
second rule.

Migration of the governed repositories follows the gate as a report first, then refusal, as the
existing documentation rules do.

Settled by the owner on 2026-12-24 (D-247):

- Numbering gaps are admitted. A non-contiguous sequence is legal; the check refuses only a
  duplicate and a re-deletion. The existing di-effect and ETHOS numbers are not renumbered.
- Symphron's documents are English-primary with Chinese (zh) as translation, and its docs
  structure migrates on that basis.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`repository-governance` (the documentation registry's form checks, the governance text on
records that no longer govern, and the writing contract) and `repository-paradigm`
(`decision-record-form`, `document-metadata-keys`). `skip_specs: true` while this is a draft.

## Impact

The documentation form checks and their tests, the documentation contract page for the written
convention, and the governed repositories' pages and decision records. No page's meaning
changes; only its form and its links.
