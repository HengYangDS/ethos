# Tasks

## 1. Name an empty recorded address in a correction

- [x] 1.1 Validate a correction's two sides apart in `src/ethos/adapters/repo/commit/history.py`, so
      `expected` may give an empty email and `replacement` may not; verify that a test in
      `tests/unit/adapters/repo/commit/test_history.py` admits the first and refuses the second with
      `history_repair_correction_invalid`.
- [x] 1.2 Repair a fixture commit whose author and committer emails are empty to a named address;
      verify that the history-repair test reads the replacement identity in the new commit and that
      the validation of the repair passes.
- [x] 1.3 Refuse an empty `expected` email against a commit that has an address; verify that a test
      pins `history_repair_expected_identity_mismatch`.

## 2. Never create or admit an object with an empty address

- [x] 2.1 Make `prospective_identity_gaps` read both roles for every commit and refuse an empty
      email with `commit_<role>_identity_unavailable`, keeping the declared-identity comparison for
      constrained roles only; verify with a lifecycle-commit test in `test_creation.py` and a
      `commit-msg` admission test in `test_admission.py`, each with no commit policy declared.
- [x] 2.2 Refuse an empty tagger email in the signed-tag creator before signing with
      `release_tag_tagger_identity_unavailable`, registered in
      `src/ethos/contracts/codes/gaps.toml`; verify that a test leaves no tag ref and no signing
      attempt behind.
- [x] 2.3 Add the change to `CHANGELOG.md` under `[Unreleased]`; verify that the repository's
      changelog check passes.

## Workflow follow-up

- Tell session `local_1fe0882b` (DDWG) the release that carries this Change and the exact
  `lane repair-signature --corrections` call when the prerelease is out (D-169).
