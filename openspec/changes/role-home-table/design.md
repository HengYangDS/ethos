# Design

## Context

DR-0042 fixed the seven role homes and gave the table from each role to its home to the check
after 0.2.0. The paradigm declares fourteen roles and the seven homes as `role_homes`; no gate reads
either for placement. On 2026-12-14 the sessions that own the governed repositories were asked to
move their pages to the seven homes, each in its own lane. Three of them held part of the move
because the seven names do not say where its pages go: dmgr's `docs/evidence/` (53 pages),
openai-responses-proxy's evidence pages and aigw-cli's `docs/experience/`. web-ingestion-benchmark,
which no session owns now, keeps `docs/evidence/` and `docs/history/` as well.

## Goals / Non-Goals

**Goals:**

- One declared table that each repository's move and the later check both read.
- A declaration that cannot leave a declared role without a place, or give it two.

**Non-Goals:**

- No gate reads the table, and no verdict changes. The check after 0.2.0 brings its report and
  then its refusal, in DR-0027's order.
- The homes of roles that a repository's taxonomy adds. The check states them when it arrives; it
  joins at the same declaration, read beside the taxonomy.
- How a split by language combines with the homes, which the Docs Registry leaves to the check.
- ETHOS's own move. Two explanation pages sit under `docs/governance/` (`evolution-campaign.md`,
  `provenance-and-attestation.md`); ETHOS's own documentation lane (C7) moves them or corrects
  their role.

## Decisions

**D1. The table is declared now, ahead of the check.** DR-0042 lets every repository move now, and
a move by role is a reading of this table; a table that arrives with the check would come after
the moves it should have guided. Declaring it refuses nothing, so the release freeze does not hold
it. Rejected: sending the table to each session as text, which gives seven copies and no owner.

**D2. Each role with a home has exactly one.** `policy` → `governance`, `explanation` →
`architecture`, `reference` → `reference`, `how-to` and `tutorial` → `guides`, `decision` →
`decisions`, `research`, `findings` and `evidence` → `research`, `plan` and `progress` →
`plans`. The pairs follow each home's name. `evidence` goes with `research` because an evidence
page is a dated record of what was observed, with its sources and its limits, which is what the
research home holds; `findings` are conclusions drawn from such records, and `progress` reports
against a plan. A machine reading that a tool or a requirement names by path keeps that path,
since a move would break its reader. Rejected: an eighth home for evidence, which DR-0042 closed at
seven.

**D3. Three roles are companions.** An `index` page lists the pages of the directory it sits in, a
`template` shapes the pages it is copied into, and a `history` page records the past of a subject
whose current pages live in some home. Each belongs where the pages it serves live, so a home of
its own would split it from them. They are declared as `companion_roles`; the documentation home's
own index stays directly in the home, as DR-0027 admits.

**D4. The two declarations partition the declared roles.** The paradigm refuses to load with the
registered code `paradigm_role_place_invalid` when a declared role is in neither, is in both, or
maps to a name outside `role_homes`. A role added to the vocabulary later therefore has to be placed
in the same edit. Rejected: leaving a role without a row to mean "companion", which would let a
forgotten row pass as a decision.

## Risks / Trade-offs

- A page whose content fits two roles now has two different homes to choose between; the page's
  declared role decides, and a wrong role is corrected on the page, not by a second home.
- Repositories that moved before this table may have placed `evidence` pages elsewhere; the check
  will report them, and the move is one more rename in their own lane.
- DR-0042 says the record does not decide the table. That stays true: this Change decides it, and
  DR-0042 gains one sentence that points to the declaration.
