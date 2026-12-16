# Design: release head of 0.2.0-beta.16

## Context

See proposal.md, Why. The census is `build/runtime/work/beta-16/census-unreleased-20261216.md`
(local evidence of the release lead's session): a reader that did not write the entry reads `dev` at
`d4adff34a` with Git alone, against every Change archived since `v0.2.0-beta.15` (`9eab17bf2`,
2026-12-13) and against the shipped policy files.

`d4adff34a` is 183 commits after the previous tag. The lane that lands just before this release,
`empty-address-repair`, is the reason the release is cut at all (D-169), and its two `CHANGELOG.md`
lines were written under `[Unreleased]` in the lane (`748abd36b`); the census decides whether any
other change since the tag has no line.

## Goals / Non-Goals

Goals: an entry that states every change an installer, a session or a required check can see, each
line true at the release head; `VERSION`, `[release.upgrade_from]` and `defects/` consistent with
it.

Non-goals: editing a published release page on either Forge; any change to gates or
specifications. Code changes only where the review or the copies run finds that the release could
not publish or would add a gap.

## Decisions

1. **The release states dev at `d4adff34a`, not one repair.** D-169 asked for D-168's repair alone
   as the reason to cut early, not for a release that hides the other Changes dev carries since
   beta.15. The census covers the whole diff, and every observable change it finds gets its line.
2. **D-168's two lines move from `[Unreleased]` into the entry unchanged.** They were written by the
   lane that ships them, so the census reads them as written text to check, not as missing rows.
3. **A changeset that is not in any tag states its own release date.** The entry carries the day the
   tag is intended for, as beta.15's did; if the tag falls on another day, the follow-up moves the
   date to that day and records why here. The intended day was 2026-12-16; the release steps
   passed midnight, so the entry is dated 2026-12-17, the day the tag is made.
4. **Defects that this release repairs are deleted, not closed.** The rule landed in beta.15
   (`resolved-defects-leave`): the release that ships a repair deletes the entry and names it. The
   census's row for `defects/` reads the state field of every entry rather than its filename.
5. **The independent census is a reader that has not written the entry.** It reads with Git alone,
   in one run, and its result is kept under `build/runtime/work/beta-16/`. A row it reports as
   missing gets a line; a line it flags is corrected or removed with the reason in this Change.
6. **The release keeps the beta.15 copies-run rule.** DR-0029's copies run is read by a session
   other than this one before the tag, and its gaps are compared with what the accepted runtime
   reports on the same heads.
7. **One new gap of dmgr is waived for this release by DR-0046.** The copies run found dmgr
   passing under 0.2.0-beta.15 with 0 gaps and blocking under the candidate with 12, all from
   `source_format_drift` on an active Change's Markdown; R14 does not except it because no
   earlier release reported the rule. The owner chose a recorded waiver (2026-12-16 23:55,
   「按照建议」) over waiting for dmgr's dev, which needs dmgr's own lane closeout and the
   owner's word. `docs/decisions/dr-0046-copies-run-waiver-dmgr.md` records it and waives
   0.2.0-beta.16 alone.

## Risks / Trade-offs

An entry written from the census can still miss a change that has no archival trace: a policy file
edited and reverted, or a behaviour reached only through an environment variable. The census reads
the tag against `dev` with Git, so a change that never touched a tracked file stays invisible to it;
the proof's own gates cover behaviour, not the entry's completeness. A release cut from `d4adff34a`
also carries every change dev holds, including ones whose intent the owner may not want early; the
entry states each of them, which makes the release larger than D-169's single repair, and the owner
can still choose to hold the tag.
