# Design: release head of 0.3.0-beta.2

## Context

See proposal.md, Why. The lane cuts from accepted `candidate/dev` `19a8fbe01`, where `dev`, `main`
and `candidate/dev` agree, and both peers publish `19a8fbe01` on `dev` and `main`. The entry is
dated 2026-12-27, the tag's day. If the tag does not fall on the day the entry is dated, move the
entry's date to the tag's day and say in this design why it moved.

`v0.3.0-beta.1..19a8fbe01` is 113 commits, with nine Changes archived since the tag:
`lane-operations`, `test-budget-step-135`, `budget-recheck-0-3-0-beta-1-product`,
`change-scope-gates`, `fast-forward-prestate-identity`, `known-defect-entries`,
`prepush-invocation-scope`, `quality-gate-rule-text` and `rebuild-host-bound-path`. At `19a8fbe01`
`defects/` holds 108 entries, two of them `state: "closed"`:
`accepted-ref-no-recovery-to-attested-head`, whose repair shipped in 0.2.0 and which the releases
left in place, and `prepush-hook-revalidates-attestation-set`, repaired by
`prepush-invocation-scope` of this release. The second is deleted and named in the CHANGELOG
entry; 107 entries remain, one closed.

## Goals / Non-Goals

**Goals:**

- An entry that states every change an installer, a session or a required check can see, each line
  true at the release head, and that names the journeys the target does not qualify and the
  releases it upgrades from.
- `VERSION` and `[release.upgrade_from]` consistent with the entry.

**Non-Goals:**

- Editing a published release page on either Forge, or any change to gates or specifications.
- Repairing product code. Code changes only where the review finds that the release could not
  publish or would add a gap.

## Decisions

1. **The version is `0.3.0-beta.2`.** The accepted release line is 0.3.0; its second numbered
   prerelease is `0.3.0-beta.2`. No change since `v0.3.0-beta.1` alters a documented argument,
   exit code or persisted-state contract incompatibly, so the entry carries no Breaking line.
2. **The entry is written from the census of the Changes archived since the previous tag and of
   the source, schema and command-reference diff.** Every observable change gets a line.
   `test-budget-step-135` and `budget-recheck-0-3-0-beta-1-product` move internal budget records
   and thresholds, and `known-defect-entries` adds defect records; the entry names none of them.
   The two Unreleased notes kept from the previous entry, `ethos lane lease revoke` and the proof
   refusal's repair, stay in the new entry.
3. **`[release.upgrade_from]` is derived, not chosen.** `ethos lane upgrade-from --json` at the
   lane head after the `VERSION` commit names the releases the record upgrades from; the existing
   entries stay.
4. **The target declares the journeys of the current release pipeline**, unchanged since beta.1:
   the adopter journey on macOS arm64, Linux x64 and Linux arm64 from the GitHub release; it does
   not qualify Windows x64, the Homebrew channel, GitLab-hosted CI or GitLab publication, receipted
   rollback from a declared pin, a pin followed across landings, or interruption recovery and
   uninstall while a consumer runs. The entry names them.
5. **Defects.** `prepush-hook-revalidates-attestation-set` is repaired by this release, so it is
   deleted and named in the entry. The entry closed earlier by 0.2.0 is left unchanged, as 0.2.0
   left it.

## Risks / Trade-offs

- If a Change lands on `dev` between the release head and the tag, the entry is read again against
  the diff from the release head to the tag's head and corrected if a line is missing or wrong.

## Migration Plan

None. No supported command, argument or stored shape changes incompatibly.
