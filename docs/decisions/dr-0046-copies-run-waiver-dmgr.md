---
subject: ethos:decision:copies-run-waiver-dmgr
role: decision
state: canonical
decision_id: DR-0046
decision_status: accepted
date: 2026-12-16
relations:
  current_owner: ../../openspec/specs/distribution/spec.md
  updates: DR-0029
---

# DR-0046: One New Required Gap of dmgr Is Waived for 0.2.0-beta.16

Purpose: preserve the owner's waiver of the one new required gap that the copies run found before
the tag of 0.2.0-beta.16, the ground it stands on, what the release then carries, and when the
waiver is spent.

See also: [DR-0029: The Release Candidate Gate Gains the Law, and Its Dates Become Earliest
Dates](dr-0029-release-candidate-gate-successor.md), whose copies-run rule and R14 this record
waives one gap of, and whose final bullet allows a later waiver as a successor record that names
it; and [DR-0040: The Gate Keeps the Rows That Have Work, and 0.2.0 Keeps Its
Freeze](dr-0040-scope-cut-to-rows-with-work.md), a successor that names DR-0029.

## Context

DR-0029's copies-run rule forbids a tag while a disposable copy of a governed tree shows a new
required gap or refusal that the tree's predecessor runtime did not show, outside R14's one
exception: an earlier release reported the rule, and this release ships its repair.

The copies run of 0.2.0-beta.16 proved the 13 governed trees other than ETHOS itself that the
host reads, each on a disposable clone of its `dev`, one host ticket each: nine at the candidate
`899b4369d` and four (architecture-publications, architecture-publisher,
data-department-work-guidelines and ddwg-film) at the earlier candidate `cbb7985dd`. The two
heads differ only in `CHANGELOG.md` and the Change's `design.md`, so `src/`, `tools/`, `uv.lock`
and `.config/ci/` are identical at both. 10 pass with no gap. Two that block,
architecture-publisher (12 gaps) and filmkit (5), report the identical gap list under the runtime
each already accepts at the same head. dmgr passes under its accepted 0.2.0-beta.15 with 21 gates
and no gap, and blocks under the candidate with 12. The one source gap is
`source_format_drift:openspec/changes/core-mutation-survivors/proposal.md`; the other eleven
(`gate_failed` 4, `gate_execution_not_proven` 4, `gate_dependency_not_proven` 2,
`quality_obligation_unproven` 1) belong to gates that depend on the two that report it.

The cause is this release's own dev: commit `f34778bbb` narrowed the `official-openspec` row of
the format-selection policy to `openspec/changes/*/.openspec.yaml`, so an active Change's Markdown
is now checked by Prettier, and the table padding of that proposal (drafted 2026-11-17) does not
match. R14's exception does not hold: `f34778bbb` is not an ancestor of `v0.2.0-beta.15`, and
neither that release's changelog nor its `defects/` directory reports the rule.

The gap is table padding in another repository's draft Change, not a defect of ETHOS. dmgr's
maintainer has a repair (`572188b1c`, 2026-12-16 22:53:06) on its own branch
`work/20261215-build-cost` that replaces spaces on 12 lines and nothing else;
`prepare_source_format` under the candidate leaves the file unchanged (4024 bytes). dmgr's dev is
still `fbd1cf355`; moving it needs the owner's word and dmgr's own lane closeout, and the
maintainer could name no date.

## Decision

- **DR-0029 stands except as written here.** R14, the copies run and the tag rules are unchanged.
  This record waives one gap of one tree for one release.
- **The waiver.** For 0.2.0-beta.16 alone, the copies-run rule does not hold the tag for dmgr's
  new required gap, `source_format_drift:openspec/changes/core-mutation-survivors/proposal.md`,
  nor for the 11 gate gaps derived from it, at dmgr's dev `fbd1cf355`.
- **What the release states.** The 0.2.0-beta.16 entry names the waived gap, prints the count for
  each gap code across the trees that block, and names this record.
- **Scope.** The waiver covers 0.2.0-beta.16 only. A later release is held by the gap again until
  the repair lands on dmgr's dev; when it lands, the waiver has no effect left.
- **No rule changes.** No product code, specification, policy or checker changes; this record
  records the owner's choice and adds no obligation.

## Alternatives Rejected

- **Wait until the repair lands on dmgr's dev.** Rejected by the owner: the release would have no
  date, because dmgr's own closeout stands blocked and its dev needs the owner's word.
- **Return the format-selection row to 0.2.0-beta.15's bytes.** Rejected: it would reopen the
  refusal-repairs decision inside a release lane and change what the product checks.
- **Leave dmgr out of the copies run.** Rejected: the copies run reads every governed tree the
  host reads, and a tree left out is a gap not measured.

## Consequences and Boundary

- 0.2.0-beta.16 is tagged while one of the 13 copies shows a new required gap that its accepted
  runtime does not. dmgr's users see the same report until the repair lands on its dev.
- The waiver is this record. It replaces no sentence of DR-0029's copies-run rule; DR-0029
  carries the mark of this record in its relations.
- The gap stays the business of dmgr's own lane, and the 11 derived gaps clear with it.

## Evidence and Revisit

- The copies-run record is `build/runtime/work/beta-16/copies-20261216/README.md`, local evidence
  of the releasing session, with the candidate and control proofs' JSON beside it.
- The owner gave the waiver on 2026-12-16 23:55, in the words 「按照建议」, answering the release
  lead's report that offered a successor record naming DR-0029 as its recommendation. Decided by
  the owner; prepared for the record by the release lead.
- Revisit when the repair lands on dmgr's dev, where the waiver is spent; retire this record
  together with DR-0029 when 0.2.0 has shipped.
