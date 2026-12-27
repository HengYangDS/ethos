# Tasks

## 1. Release entry

- [ ] 1.1 Move `VERSION` to `0.3.0-beta.3` and turn `[Unreleased]` into the `0.3.0-beta.3` entry,
      dated 2026-12-28, the tag's day. Done when `VERSION` reads `0.3.0-beta.3` and
      `changelog_errors(target="0.3.0-beta.3")` returns `()`, with an empty `## [Unreleased]`
      heading above the entry.
- [ ] 1.2 State every observable change the five Changes archived since `v0.3.0-beta.2` and the
      source and document diff show, and name the not-qualified journeys. Done when the entry
      states the `publish --rebuild` repair for a re-created tag and the directory-README index
      ceiling sentence, and names the not-qualified journeys.
- [ ] 1.3 Record what the release upgrades from. Done when `ethos lane upgrade-from --json` passes
      at the lane head after the `VERSION` commit against the committed
      `[release.upgrade_from]`, and the entry names the derived releases with their counts.
- [ ] 1.4 Check `defects/`: delete every entry whose repair ships in this release and name it in
      the entry. Done when `rebuild-tag-judged-under-todays-changelog-grammar` is deleted and named
      in the entry, with 107 entries left.

## 2. Acceptance

- [ ] 2.1 Read the lane's diff against `dev` with an independent review. Done when a reviewer that
      has not seen the lane covers every changed path and each of its comments has a verdict.
- [ ] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a changed path. Done when none reports a finding on the committed head.

## Workflow follow-up

- Archive with `archive-all.zsh`, the full proof at the archive head, land, closeout and bootstrap
  the accepted root.
- Before the landing, rehearse the release build on GitHub: publish the lane's proposal ref and
  dispatch `ETHOS CI` with `rehearse_head`; rehearse again when the release head moves.
- Publish `dev`, then `main`, to each declared peer; qualify the release head on both Forges;
  create the signed annotated tag with `ethos land --release` and publish it.
- Build the published release on `main`, run the hosted journey with `journey_previous`, accept
  the release on the releasing host with `ethos release accept`, and install it as the host's
  global `ethos`.
- If the tag does not fall on the day the entry is dated, move the entry's date to the tag's day
  and say in `design.md` why it moved.
