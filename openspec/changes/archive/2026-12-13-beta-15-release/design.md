# Design: release head of 0.2.0-beta.15

## Context

See proposal.md, Why. The census is
`build/runtime/work/beta-15/census-unreleased-20261213.md` (local evidence of the release lead's
session): a reader that had not written the entry read `dev` at `95e88ea5a` with Git alone. Since
then `dev` gained only the repair `starter-formation-interpreter` (`8d84dd54d`), whose repaired code
came in after the previous tag and is in no release.

## Goals / Non-Goals

Goals: an entry that states every change an installer, a session or a required check can see, each
line true at the release head; `VERSION`, `[release.upgrade_from]` and `defects/` consistent with
it.

Non-goals: editing a published release page on either Forge; any change to gates or
specifications. Code changes only where the review or the copies run found that the release could
not publish or would add a gap (decisions 6 and 7).

## Decisions

1. **The peer-history line moves to this release, with no note under beta.13.** The line was
   written under `[0.2.0-beta.13]` by a commit after that tag (`35c22a930`, 2026-12-08), and neither
   beta.13 nor beta.14 ships the behaviour (census F1: the commits are not ancestors of
   `v0.2.0-beta.14`, and the merge at that tag admits only `refs/heads/` Work Lane refs). The
   `CHANGELOG.md` of neither tag holds the line, so no published release page stated it either. A
   note under beta.13, as that section keeps for two lines of 0.2.0-beta.12 that were published,
   would correct a statement no release made; the line moves without one.
2. **Two removed fields carry BREAKING, each on its own Removed line.** Its Change marks the
   removal of `governance_context.agent_guidance.sources[].sections` as breaking, and a session
   that read `sections` on beta.14 stops finding it; that line also names the `writing` role and
   `nonblank_lines`. The docs registry result's `unindexed_plans` leaves in the same way and is
   marked alike (review S5). The docs-state line under Changed carries no marker: the old states
   stay accepted while reported, and their end after 0.2.0 is stated under Deprecated.
3. **The starter evolution refusal is not marked BREAKING.** Starter evolution now refuses a
   repository without the version file (`starter_evolution_version_source_missing`). Formation has
   written that file since before 0.2.0-beta.14 (`starter/formation.py` at the tag writes
   `VERSION` for every formed repository), and the paradigm requires the file, so the refusal
   reaches only a repository that already fails the paradigm. It is stated under Fixed, with the
   repair it belongs to (review N3, N4).
4. **Defects that this release repairs are deleted, not closed.** The rule landed in this release
   (`resolved-defects-leave`): the release that ships a repair deletes the entry and names it. The
   three closed entries at the lane's base are `blocked-proof-hides-reported-gaps`,
   `forge-accepted-history-with-foreign-unsigned-commits` and
   `publication-ends-unknown-on-one-failed-read-back`; the entry's figures are read again at the
   release head.
5. **The release is cut without `full-proof-readiness`.** That lane is stale on `dev` and waits for
   its owner's word to refresh; its session answered on 2026-12-13 that it will not land before the
   cut and asked that the release go without it. Its `[Unreleased]` line lands with it afterwards.
6. **The publication passes the version file, and the assembler takes nothing else.**
   `release-tag-argument-removal` (`91a35f216`, after the previous tag) removed `--tag` from the
   publication step and put nothing in its place, while `tools/ci/delivery/release_assets.py`
   still required `--tag` or `--version-file`; the step would have exited 2 at the first tag
   (review M1). The step now passes `--version-file VERSION` from the tag's checkout, the
   assembler drops `--tag`, which no caller passes any more, so the tag has one source, and a test
   parses every workflow step that runs the assembler with its own parser. Nothing released
   carried the defect, so the entry states the call site, not a fix.
7. **The adopters' CI model keeps the `jdx/mise-action` pin of 0.2.0-beta.14.** The supply move
   `0f84847e6` also moved the model's pin to v5.5.0. In the copies run, `di-effect` passes under
   its own runtime (0.2.0-beta.14) and blocks under the candidate on one root gap,
   `source_generated_bytes_mismatch:.github/workflows/ci.yml`, whose only difference is that pin;
   its two other gates block only by depending on it. The law freeze (DR-0029, restated by
   DR-0038) lets a supply move that adds a gap land inside the freeze only by the owner's word,
   and no word covers this one, so the model line returns to its beta.14 bytes. ETHOS's own
   workflows do not use the action. The move returns after 0.2.0, or earlier by the owner's word,
   with the regeneration it needs stated as breaking. Reverting this line restores the move.
8. **The review's findings are answered in the entry, except three.** M1 by decision 6; M2, S1,
   S2, S4 to S11 and N2 to N6 by edits to the entry; S12 by decisions 2 and 3 and task 1.2; N7
   by task 1.4's record. S3, the GitLab job `ethos:hosted-checks`, gets no line: it belongs to
   ETHOS's own pipeline, and no installer, session or adopter's check sees it. N1 gets no edit:
   DR-0041 is a dated record, not edited after acceptance, and the deleted entry is named in this
   release's entry.
   The independent read of the three CI diffs, which the model review does not read, confirmed
   them and found one nit: the publication names the GitHub release by the dispatched
   `release_tag` and its download addresses by `v` and the version file, and no step compares the
   two. It gets no change: the release builds before it admit their bytes only by the signed tag
   `v<version>` at the dispatched head, since a hosted runner holds no repository proof, and
   `ethos land --release` signs no other name, so the two differ only when a second tag names the
   same head.

## Risks / Trade-offs

- [A landing follows the release head before the tag] → the entry is read again against the diff
  from the release head to the tag's head before the tag.
- [A line states a figure that moves before the tag (defect counts, the supply bound)] → figures are
  read at the release head, and a time-relative reason is replaced by its lasting one (census F6).
- [The census reader read `dev` before the repair] → the repair needs no line (its code is in no
  release), and this lane's own reading of `git diff 95e88ea5a..<base>` confirms nothing else
  entered.

## Migration Plan

None for adopters beyond what the entry states. The release lane lands like any other; the tag is
created from the landed head by the release day job.
