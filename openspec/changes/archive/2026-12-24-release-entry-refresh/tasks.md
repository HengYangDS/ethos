# Tasks

## 1. Continue the release record

- [x] 1.1 Bind this Change as the continuation and merge `candidate/dev` with
      `ethos lane refresh-base --strategy merge`. Done when the head has parents `5de3f71d4` and
      `403dbbd9a`. Done at `a5f50b678`: parents `72a2cb57d` (with `5de3f71d4` as ancestor) and
      `403dbbd9a`.
- [x] 1.2 Resolve the `CHANGELOG.md` conflict: keep `candidate/dev`'s new entries in the
      `0.3.0-beta.1` section and leave `## [Unreleased]` empty. Done when every bullet of
      `candidate/dev`'s Unreleased section appears in the entry and
      `changelog_errors(target="0.3.0-beta.1")` returns `()`. Done at `06b403486`: all 19 bullets
      present, `changelog_errors` returned `()`.
- [x] 1.3 Update the `upgrade-from` line of the entry to the read at the merged head: 17 subjects
      pin 0.2.0, none unlisted, none unread, none unrecorded. Done when the line names 17 subjects
      and the head it was read at. Read at `a5f50b678`: pass, 17 subjects pin 0.2.0, 0 unread, 0
      unrecorded; the line names 17 subjects at `a5f50b678`.

## 2. Acceptance

- [x] 2.1 Pass the full pre-check at the pre-archive head: static checks and every test that reads
      a changed path. Done when none reports a finding on the committed head. Pre-check b1pc8 at
      `f99730a85`: passed, 0 findings; static checks passed; impacted tests 121 of 572 test files,
      1,921 passed, 1 skipped in 602.84 s (`hardening/lane/precheck-b1pc8.launch.out`, ended
      14:05:10).

## Workflow follow-up

- Archive with `archive-all.zsh`, pass the incremental pre-check at the archive head, then the
  full proof at the archive head, land, closeout and bootstrap the accepted root.
- Publish the lane's proposal ref to GitHub (fast-forward from `5de3f71d4`), rehearse the release
  build with `rehearse_head`, then publish to GitLab and rehearse there if needed.
- Publish `dev`, then `main`, to each declared peer; qualify the release head on both Forges;
  create the signed annotated tag with `ethos land --release` and publish it.
- Build the published release on `main`, run the hosted journey, accept the release on the
  releasing host with `ethos release accept`, and install it as the host's global `ethos`.
- If the tag does not fall on the day the entry is dated, move the entry's date to the tag's day
  and say in the release design why it moved.
