# Tasks

## 1. Release entry

- [x] 1.1 Amend the `0.3.0-beta.3` entry for `change-scope-gates-followup` and the defect count at
      `14ab73dda`. Done at `f7067b100`: `changelog_errors(target="0.3.0-beta.3")` returned `()` and
      `preamble_errors` returned `()`; the entry has one Fixed line for the
      `ethos plan --changed --json` repair and `change-scope-gates-followup`, and the count
      sentence reads 111 entries.
- [x] 1.2 Record what the release upgrades from at the new head. Done at `f7067b100`:
      `ethos lane upgrade-from --json` returned `pass ready`, derived 0.3.0-beta.2 as
      `attested-main`; 23 subjects read (22 inside the window pinning 0.3.0-beta.2, 1 outside it
      pinning 0.2.0-beta.12), 3 unread, 0 unrecorded, the same counts the entry states.

## 2. Acceptance

- [x] 2.1 Read the lane's diff against `dev` with an independent review. Done: a fresh
      general-purpose agent reviewed `14ab73dda..441c657fd` and found no blocker; its nits were the
      archive count (six to seven, `beta-3-0-3-0-release` named) and the tasks indent (fixed at
      `468d1cc02`); its remaining nit is the commit scope of `441c657fd`, kept as written.
- [x] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a changed path. Done at `7ff2fb6ca` (tree `2ffa1f045`): static checks passed; the
      ticketed precheck passed with 0 findings (impacted tests 707 passed, 1 skipped in 133.58 s;
      ticket b3r2-pc1, admitted and released 06:44:05 to 06:46:35).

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
