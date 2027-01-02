# Design: release head of 0.3.0-beta.4

## Context

See proposal.md, Why. The lane cuts from accepted `dev` `63c85bed7`, where `dev` and
`candidate/dev` agree; GitHub carries it on `dev` and GitLab is unreachable since the owner's
broadcast of 2026-12-31 22:28 (GitHub single peer, GitLab pending). The entry was dated
2027-01-01, the day it was first written; the lane was refreshed onto the frozen head
`2f359e49a` on 2027-01-02 and the tag falls on 2027-01-02, so the entry's date moved to
2027-01-02 to the tag's day as this design requires.

`v0.3.0-beta.3..2f359e49a` is 89 commits, with seventeen Changes archived since the tag. At
`63c85bed7` `defects/` holds 111 entries; two are repaired by `di-effect-feedback-fixes` of this
release and are deleted and named in the entry, leaving 109.

## Goals / Non-Goals

**Goals:**

- An entry that states every change an installer, a session or a required check can see, each
  line true at the release head, and that names the journeys the target does not qualify and the
  releases it upgrades from.
- `VERSION` and `[release.upgrade_from]` consistent with the entry.

**Non-Goals:**

- Editing a published release page on either Forge, or any change to gates or specifications.
- Repairing product code. Code changes only where the review finds that the release could not
  publish or would add a gap.

## Decisions

1. **The version is `0.3.0-beta.4`.** The accepted release line is 0.3.0; its fourth numbered
   prerelease is `0.3.0-beta.4`. No change since `v0.3.0-beta.3` alters a documented argument,
   exit code or persisted-state contract incompatibly, so the entry carries no Breaking line.
2. **The entry is written from the census of the seventeen Changes archived since the previous
   tag and of the source and documentation diff.** Eight of them (`budget-recheck-0-3-0-beta-3`,
   `product-budget-step-100`, `landing-sequence`, `lifecycle-names-notice`,
   `release-guide-journey-previous-tags`, `plan-wording-three-powers`, `index-patch-header-scope`,
   `supply-advisory-lock-refresh`) change no observable product behaviour and are not named in
   the entry; `index-patch-header-scope`'s repair shipped in 0.2.0-beta.11, and
   `lifecycle-names-notice`'s help-text sentence stands in the published 0.2.0 entry.
   `docs-role-home-gate` adds the `document-role-home` obligation, which this release reports
   without refusing; `commit-type-style` and `ci-mise-action-pin` change the paradigm and
   the shipped CI model; `forge-template-defaults`, archived after the entry was first written
   and named under Added when the lane was refreshed, ships the default forge template set; the
   rest are reported under Fixed.
3. **`[release.upgrade_from]` is derived, not chosen.** `ethos lane upgrade-from --json` at the
   lane head after the `VERSION` commit names `0.3.0-beta.3`; the existing entries stay.
4. **The target declares the journeys of the current release pipeline**, unchanged since beta.1:
   the adopter journey on macOS arm64, Linux x64 and Linux arm64 from the GitHub release; it does
   not qualify Windows x64, the Homebrew channel, GitLab-hosted CI or GitLab publication, receipted
   rollback from a declared pin, a pin followed across landings, or interruption recovery and
   uninstall while a consumer runs. The entry names them.
5. **Defects.** `lane-format-paths-takes-one-path` and
   `docs-decision-execution-content-false-positives` are repaired by this release, so they are
   deleted and named in the entry.

## Risks / Trade-offs

- GitLab publication remains pending; the release is published to GitHub only and the entry does
  not claim GitLab. If a Change lands on `dev` between the release head and the tag, the entry is
  read again against the diff from the release head to the tag's head.

## Migration Plan

None. No supported command, argument or stored shape changes incompatibly.
