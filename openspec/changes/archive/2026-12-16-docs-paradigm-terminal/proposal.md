# Proposal

## Why

The [Docs Registry](../../../../docs/governance/docs-registry.md) states one form for every page's
front matter and for every decision record, and no gate reads most of it. Across the twelve governed
repositories with documentation on this host, pages and records carry keys the form does not have
(`owner`, `record_reviewed`, `decision_changed`, a capitalised `Status:`), records lack `date` or
write a status or date line in their body, a second index sits beside a decisions README, and an
index lacks the row of a number. The owner asked that decision records follow one strict form and
that other pages share one form where they can (2026-12-16); a rule that no check reads is kept only
by memory.

## What Changes

- The paradigm reports `document-metadata-keys`: a page's front matter holds the declared metadata
  fields and no other key, scalar keys first in the declared order and `relations` last. A decision
  record also holds the declared decision fields, which the paradigm now declares: `decision_id`,
  `decision_status` and `date`.
- The paradigm reports `decision-record-form`: in the decisions directory, a record's `role` is
  `decision` — with the `decision_id` of its number and `decision_status` the docs registry then
  reads — its `date` is a day, its body writes no status or date line, the directory holds only
  records and its README, and the README's table has a row for each number from 1 to the highest.
- The departing-state repair leaves an indented `Status:` example as written, as it already left a
  fenced one: the repair reads the body's code blocks with the parser the report reads.
- Both are reporting obligations: each gap is named with its repair and no verdict changes. Each is
  armed only in a later release that ships its repair, as the paradigm's rule for a new obligation
  states. ETHOS's own tree has no such gap.
- The shared front-matter read decodes a page as UTF-8 with a leading byte-order mark dropped, as
  the paradigm's own page reader already does. A marked page now declares the metadata its author
  wrote in the docs registry, docs health and design integrity instead of reading as missing it;
  that is the one reader change outside the two reporting obligations.

Not in this Change: role homes (DR-0042 and DR-0044 place that check after 0.2.0), the content of a
record's sections, a README naming every page of its directory, a banner or a reverse relation, the
index's columns, and any repair that writes a file.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: the paradigm declares the decision fields and reports the two document
  obligations.

## Impact

- `src/ethos/contracts/paradigm/paradigm.toml` and its declaration model: `decision_fields`, and the
  two obligations in the reporting list.
- `src/ethos/repository/paradigm/documents.py` raises the gaps, and `page_repair.py` reads the
  body's code blocks with the same parser.
- The shared conforming test tree drops its second index and gives its record a date and an index
  row; the paradigm convention tests gain the cases.
- `docs/governance/docs-registry.md` and `CHANGELOG.md` name what is reported.
- Governed repositories see new reported gaps and no new refusal.
