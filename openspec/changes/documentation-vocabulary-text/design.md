# Design

## Context

See proposal.md (Why). The values live in `src/ethos/contracts/paradigm/paradigm.toml`
`[documents]`: `metadata_fields`, `states`, `roles`, `reserved_states`, `role_homes` and the
`[[documents.departing]]` rows. The repository-paradigm specification states that the role homes are
declared for every governed repository and that no gate reports a first-level directory outside
them. The code still holds the reader floor and retained consumers to `canonical` and the departing
`active` (`requires_reader_guidance` in `registry/docs/health.py`), until the departure completes
after 0.2.0.

Two other texts touch the same subject. DR-0027 (2026-11-14) keeps "subjects, their names and their
number" and "the subjects, names and axes of a layout" with each repository. The active draft
direction-carriers lists, for its step 5 after 0.2.0, a successor to that DR-0027 sentence and an
amendment of the Docs Registry's portability boundary, "with the code that reports". It was written
before the owner decided the names.

## Goals / Non-Goals

Goals:

- Every page that explains a documentation vocabulary says what is true now: the values are the
  paradigm's, their meaning is the Docs Registry's, page state is the lifecycle, and the first
  level of a documentation home is the seven role homes, not yet checked.
- The owner's decision of 2026-12-10 has a tracked record with its reason, alternatives and order.

Non-Goals:

- Any check, declared value or verdict change; any page move.

## Decisions

**D1. The Docs Registry owns the meaning, the paradigm the values, and no page lists the values
again.** The new section and the corrected sentences name `[documents]` and say what a state, a role
and a role home are for; they do not list the roles or the seven names. DR-0042 lists the seven
names because a record is fixed at acceptance and is the decision's evidence, not a maintained copy.
*Alternative*: list the values on the page for the reader's convenience. Rejected: a second list
beside the declaration drifts unless a check compares them, and C2 removed exactly such copies.

**D2. The owner's decision gets its own record, which updates DR-0027.** The test of the record form
is whether DR-0027 still says something in force that the new record does not carry: it does (its
invariants, rules and order), so the new record updates it rather than superseding it, and DR-0027
gains `updated_by` and the mark "(Added to by DR-0042.)" after the two passages that keep a layout's
names with each repository. DR-0011's affected sentence already carries a mark from DR-0027, which
narrowed it, so it is left alone. *Alternative*: leave the decision in the archived design of
`documentation-declaration`. Rejected: an archived design is not where a reader looks for a choice
that outlives one Change, and DR-0027 would keep contradicting the owner.

**D3. The law text comes now; the reader stays with its later Change.** The decision is made and
the paradigm already declares the names, so the page that explains the documentation law says so
now, with the plain sentence that no gate reads the role homes yet and that the check reports before
it refuses, in DR-0027's order. This takes from the direction-carriers step 5 only its two text
rows (the successor for DR-0027's sentence and the amended portability sentence); the reader, the
role-to-home table and the refusal stay there. *Alternative*: wait for step 5. Rejected: until
then the current law contradicts an owner decision, and the text changes no verdict, so it is
admitted before the freeze (DR-0035).

**D4. The language rule is stated as the owner gave it and nothing more.** Language variants are
siblings of equal depth under one parent, and none sits inside another; the base admits any number
of languages. The relayed words of 2026-11-23 say the variants are parallel and that more languages
may come. Equal relative path sets in every language was a proposal of the documentation plan, not
an owner decision, so it is not written. No gate reads the rule.

**D5. No meaning table for the fourteen document roles.** The plan's "role vocabulary" is met by
distinguishing a page's role from the home it lives in and by naming where each is declared. A
per-role meaning table would be a second list beside `roles` with no check. If readers need each
role's meaning, the paradigm's declaration is the place for it, as a description per value.

## Risks / Trade-offs

- [A reader takes the role-home sentence as enforced] → The section says in its first lines that no
  gate reads the role homes yet, and the specification's scenario says the same.
- [The direction-carriers draft keeps two rows that this Change has done] → Its owner is told when
  this Change lands; its step 5 keeps the reader, the table and the refusal.
- [The language rule has no check] → It is stated as law with that limit; a check is a later
  Change of its own.
