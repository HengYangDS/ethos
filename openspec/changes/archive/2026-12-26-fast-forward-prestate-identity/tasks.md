# Tasks

## 1. The effect's own fast-forward lends the accepted identity

- [x] 1.1 Add `accepted_line` to `adapters/repo/profile.py`, with `accepted_line_head` as its
      second element, and `_lent_prestates` to `adapters/repo/git_effect_observation.py`, and
      pass the effect's updates into `_effect_identities`. Done when the existing cases of
      `tests/unit/lanes/test_pre_adoption_legacy_refs.py` pass unchanged and no function of the
      two files passes the repository's pinned complexity.
      Evidence: the code landed on `dev` at `d3ada972d`; at the lane head on 2026-12-26 the
      module `tests/unit/lanes/test_pre_adoption_legacy_refs.py` passes (with the module of 1.2,
      41 cases) and the code-static and architecture gates pass in the pre-check.
- [x] 1.2 Add `tests/unit/mutation/test_git_effect_fast_forward_identity.py`. Done when its
      cases pass on the supported Python (3.14). Every case starts from the state that the
      closeout meets: a declared `accepted_ff` mirror at a pre-adoption commit that the
      accepted head does not descend from. At the effect: the same effect fast-forwards the
      accepted branch over the pre-state, under the standard name and under a legacy name;
      the mirror moves alone; both refs move to a head that does not descend from the
      pre-state; both move to a head that descends from the pre-state and not from the
      accepted head; the pre-state's history carried the profile; a recorded effect before it
      is applied and after; and what a declared absent pre-state answers for the mirror
      alone. At the closeout: the preview and the apply of a candidate that merged the
      release branch, with both branches at the merged head afterwards, and the preview
      without the merge, which names `release_mirror_diverged`.
      Evidence: the module landed on `dev` at `d3ada972d`; on 2026-12-26 at the lane head it
      passes (215 lines, with `test_pre_adoption_legacy_refs.py` 41 cases in total, Python 3.14).

## 2. Requirement texts and records

- [x] 2.1 Carry the three texts into the spec delta of `repository-governance`: one added
      requirement, two modified ones whole. Done when strict validation accepts the Change.
      The delta matches the decided texts and `openspec validate --strict` passes on the Change.
- [x] 2.2 Put the English texts and their Chinese meaning to the owner. Done when the owner
      has decided them, before the lane lands. Which release ships them is not decided here.
      Evidence: the owner decided on 2026-12-26 at 21:16, 「2 照此落地」, the three texts as
      written in the spec delta and the notes `team-division-20261224.md` (2026-12-24).
- [x] 2.3 Enter two known defects, the closeout refusal that this Change repairs, closed, and
      the refusal of a proposal ref whose Lane merged a peer's release-branch history that
      holds unsigned commits, open, and add the changelog entry. Done when both entries are
      under `defects/` and the documentation gates pass on the head.
      Evidence: the two entries landed at `2b6378843`, closed at `7e953ad3c` and `fa1afe1ef`,
      and the release that shipped the repair deleted them at `453da7ebe`; the changelog entry
      landed at `b3bfd7b73`. The documentation gates pass in the pre-check at the lane head.

## 3. Lane only

- [x] 3.1 Pass the pre-check and readiness at the lane head. Done when each passes on the
      committed head.
      Evidence: at head `61d0fafff` the pre-check passed on tree `8ff652df1` (343 passed, 1
      skipped, 0 findings, 22:03:08) and `ethos prove --readiness` passed (28 gates ran, 0
      failing, 22:58:28).
