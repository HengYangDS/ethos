# Design: release head of 0.2.0-beta.17

## Context

See proposal.md, Why. The census is `build/runtime/work/beta-17/census-unreleased-20261219.md`
(local evidence of this session, the landing and release session `local_d3b477c3`), with its
landing-head supplement for `v0.2.0-beta.16..d7eb0d7ff`: a reader that did not write the entry
reads `dev` with Git alone, against every Change archived since `v0.2.0-beta.16` (`22693c19b`,
2026-12-17 02:34:22 +0800) and against the shipped policy and configuration files.

`v0.2.0-beta.16`..`d7eb0d7ff` is 193 commits (182 non-merge), with 15 Changes archived since the
tag, and `interpreter-source-refusal` lands last: it is the reason the release is cut (D-185).
The census first read `24a9fd476`, the lane head of that Change (containing dev `70ea91da5`); dev
then moved by `emphasis-follows-format-owner`, `pants-test-link` and
`known-defect-prewrite-archived-attribution`, whose rows the supplement adds.

## Goals / Non-Goals

Goals: an entry that states every change an installer, a session or a required check can see, each
line true at the release head; `VERSION`, `[release.upgrade_from]` and `defects/` consistent with
it.

Non-goals: editing a published release page on either Forge; any change to gates or
specifications. Code changes only where the review or the copies run finds that the release could
not publish or would add a gap.

## Decisions

1. **The release states accepted dev at the landing head, not one Change.** D-185 asked for the
   early prerelease as beta.16's form did, not for a release that hides the other Changes dev
   carries since beta.16. The census covers the whole diff, and every observable change it finds
   gets its line.
2. **Lines already under `[Unreleased]` are written text to check, not missing rows.** They were
   written by the lanes that ship them; the census reads them as written and flags any that is
   untrue at the release head.
3. **A changeset that is not in any tag states its own release date.** The entry carries the day the
   tag is intended for; if the tag falls on another day, the follow-up moves the date to that day
   and records why here.
4. **Defects that this release repairs are deleted, not closed.** The rule landed in beta.15
   (`resolved-defects-leave`): the release that ships a repair deletes the entry and names it. The
   census's row for `defects/` reads the state field of every entry rather than its filename.
5. **The independent census is a reader that has not written the entry.** It reads with Git alone,
   in one run, and its result is kept under `build/runtime/work/beta-17/`. A row it reports as
   missing gets a line; a line it flags is corrected or removed with the reason in this Change.
6. **The release keeps the beta.15 copies-run rule.** DR-0029's copies run is read by a session
   other than this one before the tag, and its gaps are compared with what the accepted runtime
   reports on the same heads.
7. **The tag word is D-185 itself.** The owner's 2026-12-19 05:55:46 choice named the early
   prerelease `v0.2.0-beta.17` and said it is the word for this tag; the GitHub release
   protected-environment approval stays the owner's own click (D-2).

## Risks / Trade-offs

An entry written from the census can still miss a change that has no archival trace: a policy file
edited and reverted, or a behaviour reached only through an environment variable. The census reads
the tag against `dev` with Git, so a change that never touched a tracked file stays invisible to it;
the proof's own gates cover behaviour, not the entry's completeness. A release cut early also
carries every change dev holds, including ones whose intent the owner may not want early; the entry
states each of them, and the owner can still choose to hold the tag.
