# Tasks

## 1. Release entry

- [x] 1.1 Move `VERSION` to `0.3.0-beta.3` and turn `[Unreleased]` into the `0.3.0-beta.3` entry,
      dated 2026-12-28, the tag's day. Done at `7d1e4644e`: `VERSION` reads `0.3.0-beta.3`,
      `changelog_errors(target="0.3.0-beta.3")` returned `()` and `preamble_errors` returned `()`,
      and an empty `## [Unreleased]` heading stands above the entry.
- [x] 1.2 State every observable change the five Changes archived since `v0.3.0-beta.2` and the
      source and document diff show, and name the not-qualified journeys. Done at `7d1e4644e`:
      the entry states the `publish --rebuild` repair for a re-created tag and the directory-README
      index-ceiling sentence, names the not-qualified journeys, and leaves out the supply pin moves,
      the budget review and the internal tag-parameter removal. The independent review found the
      commit count and the subject wording; both are corrected in the next commit.
- [x] 1.3 Record what the release upgrades from. Done at `25359eda5`:
      `ethos lane upgrade-from --json` returned `pass ready`, derived 0.3.0-beta.2 as
      `attested-main`; 23 subjects read: 22 inside the window pin 0.3.0-beta.2 and 1 outside it
      pinning 0.2.0-beta.12; 3 unread, 0 unrecorded; the entry names the counts.
- [x] 1.4 Check `defects/`: delete every entry whose repair ships in this release and name it in
      the entry. Done at `7d1e4644e`: `rebuild-tag-judged-under-todays-changelog-grammar` is
      deleted and named in the entry; 107 entries remain, one closed.

## 2. Acceptance

- [x] 2.1 Read the lane's diff against `dev` with an independent review. Done at review of
      `4138bfe59..ee9d10e89`: a fresh general-purpose agent covered every changed path; its four
      findings (commit count 21 to 23, subject wording, tick commit subject, census paths) are
      answered in the next commit. No blocker.
- [x] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a changed path. Done at `e7973c1f7` (tree `c60b14146`): static checks passed; the
      ticketed precheck passed with 0 findings (impacted tests 1930 passed, 1 skipped in 553.65 s;
      ticket b3-pc2, admitted 01:52:27, released 02:01:57).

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
