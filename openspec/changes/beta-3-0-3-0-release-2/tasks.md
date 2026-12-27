# Tasks

## 1. Release entry

- [ ] 1.1 Amend the `0.3.0-beta.3` entry for `change-scope-gates-followup` and the defect count at
      `14ab73dda`. Done when `changelog_errors(target="0.3.0-beta.3")` returns `()`, the entry has
      one Fixed line for the `ethos plan --changed --json` repair and `change-scope-gates-followup`,
      and the count sentence reads 111 entries.
- [ ] 1.2 Record what the release upgrades from at the new head. Done when the command
      `ethos lane upgrade-from --json` passes at the lane head against `.ethos/release.toml` and
      the entry's counts sentence matches its derivation.

## 2. Acceptance

- [ ] 2.1 Read the lane's diff against `dev` with an independent review. Done when a reviewer that
      has not seen the lane covers every changed path and each of its comments has a verdict.
- [ ] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a changed path. Done when none reports a finding on the committed head.

## Workflow follow-up

- Archive with `archive-all.zsh`, the full proof at the archive head with the lane's own
  interpreter, land, closeout and bootstrap the accepted root.
- Rehearse the release build on GitHub on the new head (`rehearse_head`), publish `dev` then `main`
  to each peer, qualify the release head on both Forges, create the signed annotated tag with
  `ethos land --release` and publish it.
- Build the published release on `main`, run the hosted journey with `journey_previous`, accept
  the release on the releasing host with `ethos release accept`, and install it as the host's
  global `ethos`.
- If the tag does not fall on the day the entry is dated, move the entry's date to the tag's day
  and say in `design.md` why it moved.
