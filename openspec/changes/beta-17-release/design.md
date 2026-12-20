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

On 2026-12-20 dev moved past `d7eb0d7ff` before the lane landed: `positive-contract` reached
`bc5cceaed` and `review-verified-defects` reached `0c3cd59d8`. The lane merge-refreshed onto it at
`82c07119a`. The range `v0.2.0-beta.16..0c3cd59d8` is 222 commits (209 non-merge) and 17 Changes
archived since the tag; the two later supplements in the census file cover `d7eb0d7ff..bc5cceaed`
(`positive-contract`, row M5) and `bc5cceaed..0c3cd59d8` (`review-verified-defects`, whose five
`### Fixed` lines the Change wrote under `[Unreleased]` and the merge carried into the entry; no
row missing). The entry is dated 2026-12-20: the tag falls after the day the Change prepared it
for, and decision 3 moves the date to the tag's day.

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
   census's row for `defects/` reads the state field of every entry rather than its filename. Two
   entries leave with this release: `lane-write-identity-is-caller-supplied`, and
   `lease-actor-mismatch-names-no-handoff`, because the Change `lane-write-lease-holder` retires
   `lease_actor_mismatch` and the refusal that replaces it names `ethos lane handoff transfer`.
   The independent review found the second one still matching the code at the release head; no
   other entry mentions a retired code.
5. **The independent census is a reader that has not written the entry.** It reads with Git alone,
   in one run, and its result is kept under `build/runtime/work/beta-17/`. A row it reports as
   missing gets a line; a line it flags is corrected or removed with the reason in this Change.
6. **The release keeps the beta.15 copies-run rule.** DR-0029's copies run is read by a session
   other than this one before the tag, and its gaps are compared with what the accepted runtime
   reports on the same heads. The run found one new required gap, di-effect's
   `source_generated_bytes_mismatch:.github/workflows/ci.yml` and the nine gate gaps derived
   from it; the owner waived it for this release alone (DR-0049), and the other blocking trees
   report the same gaps under their accepted runtimes.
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

## Review findings (2026-12-20)

An independent reviewer that had not seen the lane read `git diff d7eb0d7ff..b0928317f` in its own
worktree, read-only. It reported five findings; each is answered here or in the tree.

1. **Another defect entry whose repair ships is not deleted (medium), accepted.**
   `defects/lease-actor-mismatch-names-no-handoff.md` names `lease_actor_mismatch`, which this
   release retires, and the refusal it describes now offers `ethos lane handoff transfer`
   (`identity_recovery` in `application/land/operation.py`). The entry is deleted, the CHANGELOG
   Removed bullet names both entries and 104 remaining, and task 1.4 says the same.
2. **The Breaking bullet overstates the refusal (medium), accepted.** A Lease that records no
   binding refuses only a caller with a derived identity; a caller with no derived identity is
   decided on its label, and `unavailable` is an identity basis, not a label decision. The bullet
   now scopes the first sentence to derived callers and states that an unreadable identity on a
   Lease that records a binding, readable or not, is refused with
   `lease_identity_unavailable:<branch>`.
3. **`lease_binding_unreadable` is missing from Codes added (low), accepted.** It is added in the
   gap table and named in the bullet.
4. **A wrapped code span in the Breaking bullet (low), partly accepted.** Manual folding keeps every
   inline code span on one line; `1 pins 0.2.0-beta.12` stays, because the subject is the singular
   count 1 and the beta.16 entry reads the same.
5. **Impact named `docs/decisions/` (low), accepted.** The release changes no decision record; the
   list now names the paths the diff touches, with `openspec/changes/beta-17-release/`.

Passing findings the reviewer reported: completeness, structure, upgrade-from (derived and
recorded both beta.16, beta.15 and beta.14; 16 subjects; 8 unread), `changelog_errors` `()` and
`openspec validate --strict`.
