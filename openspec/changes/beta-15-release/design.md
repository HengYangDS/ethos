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

Non-goals: editing a published release page on either Forge; any change to product code, gates or
specifications.

## Decisions

1. **The peer-history line moves to this release; beta.13's entry keeps a sentence.** The line was
   written under `[0.2.0-beta.13]` by a commit after that tag, and neither beta.13 nor beta.14 ships
   the behaviour (census F1: the commits are not ancestors of `v0.2.0-beta.14`, and the merge at
   that tag admits only `refs/heads/` Work Lane refs). The entry already has a precedent: the
   beta.13 section says of two lines that the entry of 0.2.0-beta.12 stated them and that release
   does not have them. The alternative, deleting the line from beta.13 silently, would leave a
   reader of the beta.13 release notes on the Forges with no record of the correction. The Forges'
   release pages are not edited here: a published page changes only with the owner's word.
2. **The docs-state line carries BREAKING.** Its Change marks the removal of
   `agent_guidance.sources[].sections` as breaking, and a session that read `sections` on beta.14
   stops finding it. The line also names the `writing` role, `nonblank_lines` and the migration by
   `ethos lane repair-paradigm`.
3. **The starter evolution refusal is not marked BREAKING.** Starter evolution now refuses a
   repository without the version file (`starter_evolution_version_source_missing`). Formation has
   written that file since before 0.2.0-beta.14 (`starter/formation.py` at the tag writes
   `VERSION` for every formed repository), and the paradigm reports its absence as a gap, so the
   refusal reaches only a repository that already fails the paradigm. It is stated under Changed.
4. **Defects that this release repairs are deleted, not closed.** The rule landed in this release
   (`resolved-defects-leave`): the release that ships a repair deletes the entry and names it. The
   three closed entries at the lane's base are `blocked-proof-hides-reported-gaps`,
   `forge-accepted-history-with-foreign-unsigned-commits` and
   `publication-ends-unknown-on-one-failed-read-back`; the entry's figures are read again at the
   release head.
5. **The release is cut without `full-proof-readiness`.** That lane is stale on `dev` and waits for
   its owner's word to refresh; its session answered on 2026-12-13 that it will not land before the
   cut and asked that the release go without it. Its `[Unreleased]` line lands with it afterwards.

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
