---
subject: ethos:decision:copies-run-waiver-di-effect
role: decision
state: canonical
decision_id: DR-0049
decision_status: accepted
date: 2026-12-20
relations:
  current_owner: ../../openspec/specs/distribution/spec.md
  updates: DR-0029
---

# DR-0049: One New Required Gap of di-effect Is Waived for 0.2.0-beta.17

Purpose: preserve the owner's waiver of the one new required gap that the copies run found before
the tag of 0.2.0-beta.17, the ground it stands on, what the release then carries, and when the
waiver is spent.

See also: [DR-0029: The Release Candidate Gate Gains the Law, and Its Dates Become Earliest
Dates](dr-0029-release-candidate-gate-successor.md), whose copies-run rule this record waives one
gap of, and whose final bullet allows a later waiver as a successor record that names it, as
[DR-0046](dr-0046-copies-run-waiver-dmgr.md) did for 0.2.0-beta.16.

## Context

DR-0029's copies-run rule forbids a tag while a disposable copy of a governed tree shows a new
required gap or refusal in a tree that passed its predecessor, outside R14's one exception.

The copies run of 0.2.0-beta.17 proved the 16 governed trees other than ETHOS itself that the host
reads, each on a disposable clone of its `dev`, one host ticket each, at the candidate
`238b661b9`. 12 pass with no gap. Three that block, architecture-publisher (12 gaps), filmkit (5)
and `ethos-film` (8), report the identical gap list under the runtime each already accepts at the
same head, so none of them is new. di-effect (dev `022015f6d`) passes under its accepted
0.2.0-beta.16 with 18 gates and no gap, and blocks under the candidate with 10. The one source gap
is `source_generated_bytes_mismatch:.github/workflows/ci.yml`; the other nine (`gate_failed` 3,
`gate_execution_not_proven` 3, `gate_dependency_not_proven` 1, `source_integrity_unproven` 1,
`quality_obligation_unproven` 1) belong to gates that depend on it.

The cause is this release's own dev: the shipped common CI model `.config/ci/verification.cue`
changed on dev on 2026-12-18 in commits `85fa4c262` and `583c794da`, and it renders the GitHub
verification job's upload step as
`if: ${{ !cancelled() && hashFiles('build/evidence/ci/verification.json') != '' }}` where
di-effect's `ci.yml` holds `if: always()`. di-effect's `ci.yml` was last rendered on 2026-12-16
(`1df34f411`) under the beta.16 model. R14's exception does not hold: `85fa4c262` is not an
ancestor of `v0.2.0-beta.16`, and the model change is stated in this release's changelog as a
Changed entry, not as a repair of an earlier report.

The gap is a stale render of another repository's CI file, not a defect of ETHOS or of di-effect's
product. The tree's own repair is to re-render `ci.yml` with a runtime that holds the new model.
Its selector is 0.2.0-beta.16, and a `ci.yml` rendered by 0.2.0-beta.17 fails under 0.2.0-beta.16,
so the repair cannot land on di-effect's `dev` before 0.2.0-beta.17 is tagged.

## Decision

- **DR-0029 stands except as written here.** R14, the copies run and the tag rules are unchanged.
  This record waives one gap of one tree for one release.
- **The waiver.** For 0.2.0-beta.17 alone, the copies-run rule does not hold the tag for di-effect's
  new required gap, `source_generated_bytes_mismatch:.github/workflows/ci.yml`, nor for the nine
  gate gaps derived from it, at di-effect's dev `022015f6d`.
- **What the release states.** The 0.2.0-beta.17 entry names the waived gap, prints the count for
  each gap code across the four trees that block (`gate_failed` 12, `gate_execution_not_proven` 12,
  `quality_obligation_unproven` 5, `gate_dependency_not_proven` 4,
  `source_generated_bytes_mismatch` 1, `source_integrity_unproven` 1), and names this record.
- **Scope.** The waiver covers 0.2.0-beta.17 only. A later release is held by the gap again until
  the repair lands on di-effect's `dev`; when it lands, the waiver has no effect left.
- **No rule changes.** No product code, specification, policy or checker changes; this record
  records the owner's choice and adds no obligation.

## Alternatives Rejected

- **Hold the tag until the repair lands on di-effect's `dev`.** Rejected by the owner: the repair
  needs a runtime that holds the new model, and the first such runtime is 0.2.0-beta.17 itself, so
  the tag would wait on itself.
- **Return the CI model to 0.2.0-beta.16's bytes.** Rejected: it would undo a change accepted on
  dev and reopen the Change `hosted-upload-with-report` inside a release lane.
- **Leave di-effect out of the copies run.** Rejected: the copies run reads every governed tree the
  host reads, and a tree left out is a gap not measured.

## Consequences and Boundary

- 0.2.0-beta.17 is tagged while one of the 16 copies shows a new required gap that its accepted
  runtime does not. di-effect's users on 0.2.0-beta.17 see the report until the re-render lands
  on its dev; under 0.2.0-beta.16 the tree passes unchanged.
- The waiver is this record. It replaces no sentence of DR-0029's copies-run rule; DR-0029
  carries the mark of this record in its relations.
- The gap stays the business of di-effect's own lane, and the nine derived gaps clear with it.

## Evidence and Revisit

- The copies-run record is `build/runtime/work/beta-17/copies-20261220/README.md`, local evidence
  of the releasing session, with the candidate and control proofs' JSON beside it
  (`di-effect.host.json` and `di-effect.control.json`). The owner's earlier copies-run procedures
  are read by another session before the tag.
- The owner gave the waiver on 2026-12-20, answering the release lead's question with 「1 豁免
  beta.17 这一次（推荐）」, on the report that showed the gap, its cause, and why the repair waits
  on the tag. Decided by the owner; prepared for the record by the release lead.
- Revisit when the re-render lands on di-effect's dev, where the waiver is spent; retire this
  record together with DR-0029 when 0.2.0 has shipped.
