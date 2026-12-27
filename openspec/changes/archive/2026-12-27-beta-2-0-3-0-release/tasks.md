# Tasks

## 1. Release entry

- [x] 1.1 Move `VERSION` to `0.3.0-beta.2` and turn `[Unreleased]` into the `0.3.0-beta.2` entry,
      dated 2026-12-27, the tag's day. Done when `VERSION` reads `0.3.0-beta.2` and
      `changelog_errors(target="0.3.0-beta.2")` returns `()`. Done at `74ddb008f`: `VERSION` is
      `0.3.0-beta.2`, the entry is dated 2026-12-27, `changelog_errors(target="0.3.0-beta.2")`
      returned `()` and `preamble_errors` returned `()`, and an empty `## [Unreleased]` heading
      stands above the entry.
- [x] 1.2 State every observable change the nine Changes archived since `v0.3.0-beta.1` and the
      source, schema and command-reference diff show, and name the not-qualified journeys. Done
      at `74ddb008f`: the entry states `ethos lane lease revoke`, the expired-row retirement of
      `absorbed-ref`, `consumes_rules` and its closure, the plan's `scope_state`,
      `unmatched_paths` and `selection_reasons`, fail-closed gate selection, the two paradigm
      requirements, the pre-push scope fix, the one-segment rebuild path and its retain refusal,
      the fast-forward closeout admission and the proof refusal repair; the not-qualified
      journeys are named.
- [x] 1.3 Record what the release upgrades from. Done when `ethos lane upgrade-from --json` passes
      at the lane head after the `VERSION` commit against the committed
      `[release.upgrade_from]`, and the entry names the derived releases with their counts.
      Read at `ac2bf53c9`: pass, 0 gaps; derived 0.3.0-beta.1 and 0.2.0 as `attested-main`; 21
      subjects inside the window (20 pin 0.3.0-beta.1, 1 pins 0.2.0), 3 unread, 0 unrecorded;
      the entry names the counts.
- [x] 1.4 Check `defects/`: delete every entry whose repair ships in this release and name it in
      the entry. Done at `74ddb008f`: `prepush-hook-revalidates-attestation-set`, the one closed
      entry repaired by `prepush-invocation-scope`, is deleted and named in the entry; 107
      entries remain. The closed entry repaired in 0.2.0 stays unchanged.

## 2. Acceptance

- [x] 2.1 Read the lane's diff against `dev` with an independent review. Done when a reviewer that
      has not seen the lane covers every changed path and each of its comments has a verdict.
      Done: a fresh general-purpose agent reviewed `19a8fbe01..c1884160a` and gave five findings
      (unregistered `unknown_rule_consumes`, missing `complete_fallback` reason, defects count in
      design, rebuild scan/readiness wording, fast-forward text as Fixed); they were answered in
      `0b25b4d32` and `1254d4785`, and the reviewer confirmed all five resolved with two nits,
      both folded into `1254d4785`.
- [x] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a changed path. Done when none reports a finding on the committed head. Done at
      `1254d4785`: static sessions `format_check`, `lint`, `prose`, `markdown_lint`,
      `module_layout`, `import_boundaries`, `repository_hygiene`, `config_quality` and `schemas`
      passed; the impacted tests passed at `0b25b4d32` (492 passed, 1098 s) and again at
      `1254d4785` for the changed documents (`test_changelog`, `test_markdown_length`: 78 passed);
      readiness returned only `full_proof_requires_execute`.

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
