# Design

## Context

See proposal.md for why. The validator is `decision_record_gaps` in
`src/ethos/repository/registry/docs/decisions.py`. It refuses a record unless
`decision_status` is `accepted` and `state` is `canonical`, and it asks the five sections of every
record. The form that the engine must read is the "Decision records" section of
`docs/governance/docs-registry.md`; DR-0031 records why it has four statuses and why a record never
leaves the tree.

## Goals / Non-Goals

**Goals:** the validator admits the four statuses with the obligations that the form gives each, and
reads them from one declaration.

**Non-Goals:** marking any of ETHOS's own records (D-99's C5 does that after this Change lands and
the installed engine reads the statuses); checking banners, relation pairs or index rows.

## Decisions

**D1. The statuses are a declared table of the documentation paradigm.**
`[documents.decision_status]` in `paradigm.toml` is keyed by each status's name and gives it
`in_force` and, where the form asks one, the `requires` relation key. Keying by name lets TOML
refuse a status named twice, so no hand-written uniqueness check is needed. The model
`DecisionStatus` reads each entry, and `DocumentConventions` holds the table beside `states` and
`roles`. Alternative: a constant in `decisions.py`. Rejected: the page states, the roles and the
record name are already the paradigm's, and a status list in code would be a second vocabulary
beside them.

**D2. In force decides the sections.** A record whose status is in force (`accepted`, `rejected`)
must hold the five sections with rationale. A record that no longer governs keeps what it was
written in, so the section and rationale checks are skipped for it. The title, the name, the
identity and the execution-content check bind every record, because they protect the record's
identity and the carrier boundary whatever its status. Alternative: bind the sections for every
status. Rejected: the form says a record that no longer governs keeps the sections it had, and the
records that will be marked superseded were written before the five sections existed.

**D3. A required relation is read from `relations`.** `superseded` requires `superseded_by`; a
missing key is the gap `docs_decision_relation_missing:<path>:<key>`. Its value is not resolved to a
record here: the relation's two sides are the later check named in the proposal. `deprecated` and
`rejected` require none.

**D4. `state` stays `canonical`.** The form makes the file the one carrier of its record whatever
became of the decision, so any other state remains `docs_decision_status_invalid`.

## Risks / Trade-offs

- [A repository writes `superseded` and is then checked by an older engine] → the older engine
  refuses it, as the form's section "Until an engine reads the four statuses" says; a repository
  that has written such a status keeps its engine pin at or above this release.
- [The paradigm file is also changed by the `pipeline-proof` lane] → the two touch different
  tables; the lane that lands second merges.

## Migration Plan

None for a repository: every record that passes today is `accepted` and passes unchanged. ETHOS's
own records are marked by D-99's C5 after this Change lands.
