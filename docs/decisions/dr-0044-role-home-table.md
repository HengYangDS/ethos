---
subject: ethos:decision:role-home-table
role: decision
state: canonical
decision_id: DR-0044
decision_status: accepted
date: 2026-12-14
relations:
  current_owner: ../../openspec/specs/repository-paradigm/spec.md
  updates: DR-0042
---

# DR-0044: Each Documentation Role Has One Home or Lives With the Pages It Serves

Purpose: record the table from each document role to its role home, why it is declared before the
check that reads it, and why three roles have no home of their own.

See also: [DR-0042: The first level of every documentation home is one of seven role
homes](dr-0042-seven-role-homes.md), whose table this record decides, [DR-0027: Common semantic
structure](dr-0027-common-semantic-structure.md), the
[Docs Registry](../governance/docs-registry.md#page-state-role-homes-and-language-variants) and the
`role-home-table` OpenSpec Change.

## Context

DR-0042 fixed seven role homes for fourteen document roles and left the table from each role to its
home to the check that arrives after 0.2.0; its reasoning holds once each role maps to one home. On
2026-12-14 the sessions that own the governed repositories began to move their pages to the seven
homes, each in its own lane, and three of them held part of the move because the seven names do not
say where a role's pages go: the evidence pages of dmgr and of openai-responses-proxy, and the
experience pages of aigw-cli. A table that arrives with the check would come after the moves it
should guide, and each repository would place its `evidence`, `findings` or `progress` pages by its
own reading.

Three of the fourteen roles fit no single home. An `index` page lists the pages of the directory it
sits in, a `template` shapes the pages it is copied into, and a `history` page records the past of a
subject whose current pages live in some home. Each belongs where the pages it serves live, in any
of the seven homes or directly in the documentation home. DR-0042 is to be revisited when a role
fits no home; these three fit every home rather than none, so the seven homes stand and this record
places the three.

## Decision

- **The table.** `policy` lives in `governance`, `explanation` in `architecture`, `reference` in
  `reference`, `how-to` and `tutorial` in `guides`, `decision` in `decisions`, `research`,
  `findings` and `evidence` in `research`, and `plan` and `progress` in `plans`. An evidence page
  is a dated record of what was observed, with its sources and limits, which is what the research
  home holds; findings are conclusions drawn from such records, and progress reports against a
  plan.
- **Three attached roles.** `index`, `template` and `history` have no home of their own. A page
  with one of them lives with the pages it indexes, shapes or records, or directly in the
  documentation home where DR-0027 admits it, and a home's own rule still holds: the `decisions`
  home keeps no template.
- **One place for each role.** The paradigm's `[documents]` table declares the table as `role_home`
  and the three as `attached_roles`. The paradigm refuses to load when a declared role has no place
  or two, when a role that is not declared is given a home or attached, when a home lies outside the
  seven, or when a role home holds no role.
- **A path that a reader fixes stays.** A machine-read file that a tool or a requirement names by
  its path keeps that path.
- **Declared now, read later.** The declaration refuses no page. The check after 0.2.0 reads the
  table there, compares each page's first-level directory with its role's home, and reports before
  it refuses, in DR-0027's order.

## Alternatives Rejected

- **An eighth home for evidence:** DR-0042 closed the homes at seven, and an evidence page is a
  research record.
- **A home for each attached role:** an index, a template or a history page would sit apart from
  the pages it serves.
- **A role with no row read as attached:** a forgotten row would pass as a decision.
- **The table sent to each session as text:** one copy per repository, and no owner.

## Consequences and Boundary

- No repository's verdict changes when this record lands.
- Each repository's move follows the table, in its own lane. In ETHOS at `ee1b6b647` three pages sit
  outside their role's home: `docs/architecture/generated-artifact-topology.md`, a reference page,
  and two explanation pages under `docs/governance/`. ETHOS's own documentation lane moves them or
  corrects their role.
- A role that a repository's taxonomy adds has no home in this table; the check states its home
  when it arrives.
- DR-0042 stays in force. This record replaces its statement that the check brings the table and
  adds to its condition that each role maps to one home, and each is marked.

## Evidence and Revisit

- Decided on 2026-12-14 by the agent that carries the documentation plan, under the owner's
  standing delegation to decide toward the ideal end state; the owner has not reviewed the table
  itself. The held moves were reported by each repository's own session, and those reports are
  local.
- Revisit when the check's report shows a page that its role's home does not fit, or when a
  repository holds pages of one role in two homes for a reason this table does not state.
