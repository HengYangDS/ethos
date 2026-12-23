# Design: release head of 0.2.0

## Context

See proposal.md, Why. The census is `build/runtime/work/hardening/lane/drafts-0.2.0/census.md`
(local evidence of this session `local_d3b477c3`), read with Git against every Change archived
since `v0.2.0-beta.18` (`a1512bc52`, peeling to `75c0a7def`) and against the shipped policy and
configuration files.

The lane cuts from accepted dev after `release-stable-version` landed; `dev`, `main` and
`candidate/dev` agree there. The entry is dated 2026-12-23, the tag's day; the release-day chain
tags on the day its acceptance chain completes (owner words of 2026-12-22 23:38:26, D-197;
DR-0053). If the tag does not fall on the day the entry is dated, move the entry's date to the
tag's day and say in this design why it moved.

`v0.2.0-beta.18`..`4b011e6fa` is 22 commits (17 non-merge), with three Changes archived since the
tag: `cli-surface`, `release-stable-version` and `source-budget-recheck-reading`. `defects/` is
unchanged in the range, with 104 entries, every one open.

The GitHub dev run of `4b011e6fa` failed its hosted verification: the `dependency-vulnerabilities`
gate blocked with `unapproved_or_expired_findings` because five advisories published on
2026-12-22 affect `domutils` up to 4.0.2, and the locked tree resolved `domutils` 3.2.2 through
svgo 4.1.0 -> css-select 6.0.0 -> domutils ^3.2.2. The release head overrides `css-select` to
7.0.0 (which keeps the `is`, `selectAll`, `selectOne` and `compile` exports svgo imports and
requires `domutils` ^4.0.2, resolving 4.1.2) and regenerates the lock; the dependency audit passes
with no unapproved finding.

## Goals / Non-Goals

**Goals:**

- An entry that states every change an installer, a session or a required check can see, each line
  true at the release head, and names the DR-0053 waivers.
- `VERSION`, `[release.upgrade_from]` and `defects/` consistent with the entry.

**Non-Goals:**

- Editing a published release page on either Forge, or any change to gates or specifications.
- Repairing product code. Code changes only where the review or the copies run finds that the
  release could not publish or would add a gap.

## Decisions

1. **The entry is written from the census of the Changes archived since the previous tag.** Every
   observable change gets a line, and the two DR-0053 waivers and the not-qualified journeys are
   named in the entry.
2. **`[release.upgrade_from]` is derived, not chosen.** `ethos lane upgrade-from --json` at the
   lane head after the `VERSION` commit names the releases the record upgrades from.
3. **DR-0053 lands with the release entry.** DR-0048 gains DR-0053 in `updated_by` and the applied
   mark; `docs/decisions/README.md` gains the DR-0053 row.
4. **Defects.** An entry whose repair ships in this release is deleted and named in the entry;
   entries still open keep their `since`.
5. **The dependency override ships with the release.** The `css-select` 7.0.0 override and its
   lock change are part of this Change because the release cannot qualify while the dependency
   audit blocks on `domutils` 3.2.2.

## Risks / Trade-offs

- If a Change lands on dev between the release head and the tag, the entry is read again against
  the diff from the release head to the tag's head and corrected if a line is missing or wrong.

## Migration Plan

None. No requirement or gate changes.
