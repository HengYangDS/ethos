# Design

## Context

See proposal.md for why. Three readers judge documentation today. The docs registry
(`src/ethos/repository/registry/docs/registry.py`) reads the declared metadata fields and refuses a
malformed value. Docs health and the decision validator (`decisions.py`) refuse a record's name,
identity, status, title and sections. The paradigm report
(`src/ethos/repository/paradigm/documents.py`) reports front matter, a decision record's file name,
a departing state and the retired relation. A key outside the declared fields is read by no one, and
`date` is named only by the Docs Registry's prose.

The rule that governs entry is the paradigm's "A new obligation enters as reporting": a first
release reports, a later release with the repair arms. DR-0029's law freeze from beta.11 to 0.2.0
admits a rule that reports and changes no verdict (DR-0035).

## Goals / Non-Goals

**Goals:** report every deviation from the Docs Registry's front-matter and decision-record form
that can be read mechanically and that no gate reads today, with a repair stated in words, in one
place that owns the documentation paradigm.

**Non-Goals:** a repair that writes files; a refusal; the role homes; content checks of a record's
sections; README coverage; banners, reverse relations and the index's columns. Each of these needs
its own design question answered first (the proposal's last paragraph names them).

## Decisions

**D1. The paradigm report owns the new gaps, not docs health.** A paradigm gap carries an obligation
and the reporting list decides whether it blocks; docs health has no reporting state, and a new docs
health gap would refuse at once. The paradigm already reports `document-state-departed` and
`document-relation-departed` the same way, so the two new obligations sit beside them in
`documents.py`. Alternative: a docs-health gap behind a flag. Rejected: a second reporting
mechanism.

**D2. The decision fields are declared once.** `[documents]` gains `decision_fields =
["decision_id", "decision_status", "date"]`, the one list of a record's keys. The registry and the
validator keep reading `decision_id` and `decision_status` by name, as they read `subject`, `role`,
`state` and `relations`: they interpret those values, and the registry requires each to be a string,
which a YAML `date` is not. The model refuses to load when a decision field repeats another field
or drops one of the three read by name — `decision_id` and `decision_status` by the registry,
`date` by the form — as it already does for the four metadata fields. A declaration without it
would ask every record for a day its own key order calls a stray key.
Alternative: route the registry through the list. Rejected: it would type-check `date` as a string
and refuse every record that writes a YAML day.

**D3. Two obligations, by carrier.** `document-metadata-keys` reads one page's front matter: it
applies to every page and its repair is local to the page. `decision-record-form` reads what only a
decisions directory holds: a record's date and body, the directory's content and its index. One
obligation per carrier lets a repository arm the first without the second. Alternative: one
obligation for everything. Rejected: a later release cannot then arm the page rule while the index
rule still waits for its repair.

**D4. The key order is the declared order.** `subject`, `role`, `state`, then for a record
`decision_id`, `decision_status`, `date`, then `relations`, which the Docs Registry already names as
"these keys, in this order". A page is a record when its role declares `decision` or its file name
matches the record-name pattern the rename obligation reads (`adr-3-x.md` and `DR-0004-storage.md`
as well as a grammar name): the registry reads the first, the rename repairs the second, and the
key order allows the decision fields under either, so no repair asks for a key another obligation
requires. A page whose keys are all declared but out of order is one gap with the order in its
repair. Alternative: ignore order. Rejected: the form states it, and every governed page already
follows it except the decision records of three repositories.

**D5. What the form check reads.** A record's front matter writes `role: decision`; a record-named
page whose role says otherwise is named with a repair that also writes the `decision_id` of its
number and `decision_status` where they are absent, the fields the docs registry reads once the
role is written. A `date` is a YAML date or a `YYYY-MM-DD` string. A body line
that begins, after an optional list marker and emphasis, with `Status:` or `Date:` is a status or
date line, and only inside a record — one its role declares or its name makes — since other
pages may carry a visible `Status:` paragraph. A fenced or indented block is an example that
quotes the vocabulary, not a claim. The report and the departing-state repair read the body's
fenced and indented blocks through one helper, so neither edits a quoted example; the accepted
requirement's visible `Status:` paragraph is the one outside both blocks, so an indented example
stays as written. A tracked path
directly in `<docs>/decisions/` other than a record or `README.md`, and any path below it,
is outside the directory's content. An index
row is a table row whose first cell begins with `DR-NNNN` after an optional link bracket; the
numbers 1 to the highest record number each need one. The parse reads the README's Markdown table
with the parser the documentation readers already use, so a row that names another number in a
later cell is not counted twice.

**D6. A page that the registry refuses is left to it.** A page whose front matter does not parse, or
that has none, raises no new gap: `front-matter` and docs health already name it.

**D7. A byte-order mark is a file signature, not content.** The shared `front_matter(path)` read
decodes as `utf-8-sig`, as `tracked_text` already does, so a page that opens with a UTF-8
byte-order mark reads the metadata its author wrote in the docs registry, docs health and design
integrity; before, it read as missing metadata. No unmarked page changes. The Docs Registry page's
front-matter paragraph states the same rule for its readers. A repair reads its carrier's text
with the leading mark kept, so a planned edit's preimage matches the working file as checked out
under the shared rule's LF line endings: a handler is given the text with the mark dropped, and
the plan writes the edited text back with the mark the file opened with. A repaired marked page
therefore keeps its mark, and its preview is not blocked as a changed preimage. Alternative:
revert and let the two readers disagree about one page. Rejected: the paradigm report reads such
a page's keys under the new obligation while docs health blocked it as missing them.

## Risks / Trade-offs

- [A repository reads the new reported gaps as noise] → the CHANGELOG line and the Docs Registry
  name both obligations and their repairs; each gap names its page and the edit.
- [The index parse is stricter than a reader] → a row the parse misses is reported, not refused,
  and the gap names the number, so a false report shows in the repository's own report and is fixed
  here.
- [Another lane changes `paradigm.toml`] → the new key and the two reporting entries are separate
  lines; the lane that lands second merges.

## Migration Plan

Nothing for a repository to do now: each gap is reported. ETHOS's own tree has none. A later release
ships `ethos lane repair-paradigm` edits for both and arms them; that Change names its release.
