# Design: release head of 0.3.0-beta.1

## Context

See proposal.md, Why. The lane cuts from accepted dev `1a72e6303`, where `dev`, `main` and
`candidate/dev` agree. The entry is dated 2026-12-24, the tag's day. If the tag does not fall on
the day the entry is dated, move the entry's date to the tag's day and say in this design why it
moved.

`v0.2.0..1a72e6303` is 54 commits, with nine Changes archived since the tag:
`budget-recheck-0-2-0`, `format-gates-cost`, `hosted-unacquired-jobs`, `proof-reuse-existing`,
`rebuild-message-items`, `refusals-name-their-repair`, `retire-one-time-migrations`,
`returned-records-report` and `review-remaining-defects`. `defects/` holds 104 entries; one reads
`state: "closed"`, `accepted-ref-no-recovery-to-attested-head`, whose repair shipped in 0.2.0 and
which that release left in place. One open entry, `retire-supply-release-absent-ignores-grace-days`,
is repaired by this release: `retire-one-time-migrations` removes the options it names, so the
entry is deleted and named in the CHANGELOG entry.

## Goals / Non-Goals

**Goals:**

- An entry that states every change an installer, a session or a required check can see, each line
  true at the release head, and that names each incompatibility with its migration and the journeys
  the target does not qualify.
- `VERSION` and `[release.upgrade_from]` consistent with the entry.

**Non-Goals:**

- Editing a published release page on either Forge, or any change to gates or specifications.
- Repairing product code. Code changes only where the review finds that the release could not
  publish or would add a gap.

## Decisions

1. **The version is `0.3.0-beta.1`.** The distribution specification requires an incompatible
   release line before 1.0.0 to take a minor increment through numbered prereleases. The changes
   archived since `v0.2.0` alter documented CLI arguments, the install result and persisted
   repository-state contracts, so the 0.3.0 line is selected and its first prerelease is
   `0.3.0-beta.1`.
2. **The entry is written from the census of the Changes archived since the previous tag.** Every
   observable change gets a line, and the entry names each incompatibility with its migration.
3. **`[release.upgrade_from]` is derived, not chosen.** `ethos lane upgrade-from --json` at the
   lane head after the `VERSION` commit names the releases the record upgrades from.
4. **The target declares the journeys of the current release pipeline:** the adopter journey on
   macOS arm64, Linux x64 and Linux arm64 from the GitHub release; it does not qualify Windows
   x64, the Homebrew channel, GitLab-hosted CI or GitLab publication, receipted rollback from a
   declared pin, a pin followed across landings, or interruption recovery and uninstall while a
   consumer runs. The entry names them.
5. **Defects.** `retire-supply-release-absent-ignores-grace-days` is repaired by the removed
   options, so it is deleted and named in the entry. The one already closed entry is left
   unchanged, as 0.2.0 left it.

## Risks / Trade-offs

- If a Change lands on dev between the release head and the tag, the entry is read again against
  the diff from the release head to the tag's head and corrected if a line is missing or wrong.

## Migration Plan

None. The two incompatible changes are named in the entry; a repository that still holds one of
the retired local-state shapes installs 0.2.0 first.
