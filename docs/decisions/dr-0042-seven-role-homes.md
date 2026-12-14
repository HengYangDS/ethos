---
subject: ethos:decision:seven-role-homes
role: decision
state: canonical
decision_id: DR-0042
decision_status: accepted
date: 2026-12-10
relations:
  current_owner: ../../openspec/specs/repository-paradigm/spec.md
  updates: DR-0027
---

# DR-0042: The First Level of Every Documentation Home Is One of Seven Role Homes

Purpose: record the owner's decision of 2026-12-10 on the directories at the first level of a
governed repository's documentation home, what it adds to DR-0027, and when a check reads it.

See also: [DR-0027: Common semantic structure](dr-0027-common-semantic-structure.md), [DR-0011:
Documentation portability](dr-0011-documentation-portability.md) and the
[Docs Registry](../governance/docs-registry.md#page-state-role-homes-and-language-variants).

## Context

DR-0011 let each repository choose the physical structure of its documentation. DR-0027 narrowed
that to three invariants and kept the subjects of a layout, their names and their number with each
repository. Nothing therefore fixed the names at the first level of a documentation home, and a
reader moving between governed repositories met a different set of first-level names in each.

The owner asked on 2026-11-23 that the documentation of every governed repository follow one
paradigm, provided by ETHOS as the common base. The documentation plan of 2026-12-09 put the one
question that this left open: fix the first-level names across the fleet, or keep free names with
the role carried only in each page's front matter, or fix the names for new repositories only. With
it, the plan gave the measured count of pages that fixed names would move. In ETHOS at 33fadb0ca,
four pages sit in first-level directories outside the names chosen: `_meta` 1, `concepts` 1 and
`history` 2. The census of the other governed repositories is a local document, so this record
states no figure for another repository.

DR-0027 rejected a closed vocabulary of planes, one table that would name every root and second
level, for three reasons. The direction design whose text the three review seats signed on
2026-11-15 (commit 6f6165611) answered them for a first level named by document role. Its answers
carry over with one condition: seven homes serve fourteen roles, so they hold once each role maps to
one home, which is the table the later check brings. With that table, a page's first-level directory
is compared with the home of its declared role, so a path does not stand for meaning; pages of two
kinds in one directory separate only where their roles map to different homes, so no mixture needs a
kind of its own; and the contract's three questions are met, since no carrier fixed where a role's
pages live, without one a role could not be shown to have one home across repositories, and the
paradigm owns the names while the roles stand. This reasoning is the record's; the owner's decision
answered the plan's question without addressing DR-0027's reasons.

## Decision

- **Seven role homes.** The first-level directories of the documentation home of every governed
  repository are role homes named `governance`, `architecture`, `reference`, `guides`,
  `decisions`, `research` and `plans`. The paradigm's `[documents]` table declares them as
  `role_homes`.
- **A file at the home's root and the taxonomy follow DR-0027.** A file directly in the
  documentation home, such as its index, stays there where DR-0027 admits it. The taxonomy, whose
  path under `_meta` the tool fixes today, moves in the Change that DR-0027 names for it; this
  record does not place it.
- **Subjects stay below.** Below a role home, a repository keeps its own subjects, their names and
  their number, as DR-0027 states for a layout.
- **No home is required to exist.** DR-0027's first limit holds: no rule requires a directory to
  exist, so a repository has a role home only where it has pages for it.

## Alternatives Rejected

- **Free first-level names, with the role carried only in front matter:** costs no move, and leaves
  each repository with its own names for the same homes, which is what the owner asked to end.
- **The names for new repositories only:** two shapes in one fleet, with no date at which the older
  shape leaves.

## Consequences and Boundary

- Nothing changes for any repository when this record lands. The repository-paradigm
  specification declares the role homes and states that no gate reports a first-level directory
  outside them.
- The check that reads them reports before it refuses, in DR-0027's order, and arrives after
  0.2.0. It brings the table from each document role to its home; this record does not decide
  that table. The table was declared ahead of the check on 2026-12-14, as the paradigm's
  `role_home` and `companion_roles`, so that each repository's move follows it; the check reads
  it there.
- Each repository moves its own pages in its own lane, ETHOS included.
- DR-0027 stays in force. This record adds to its passages that keep a layout's names with each
  repository and to its rejection of a closed vocabulary of planes, and each is marked.

## Evidence and Revisit

- Decided by the owner on 2026-12-10, answering the one open question of the documentation plan.
  The plan, its census and the report that carried the question are local documents; this record is
  their tracked form. The order of the check follows DR-0027, which the owner decided on
  2026-11-13.
- Revisit when the check's report shows a document role that no home fits, or a governed
  repository whose documentation another toolchain builds.
