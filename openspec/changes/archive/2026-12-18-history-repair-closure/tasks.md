# Tasks

## 1. History repair walk accepts reachable replacements

- [x] 1.1 In `observe_history_repair_mapping`, load the payload of a mapped commit that is not
      already in `payloads` by reading that commit object, keeping the existing payload equality
      check. Done when a repair whose replacement is already an ancestor of `old` validates and a
      changed payload still fails.
- [x] 1.2 Add regression tests in `tests/unit/adapters/repo/commit/test_history_repair_closure.py`
      with a mapping whose replacement descends from `old`: it now validates and reaches the
      corrected object, and a changed payload on that object still fails
      `history_repair_payload_changed`.

## 2. Commit range admission refuses superseded history

- [x] 2.1 Add `superseded_history_gaps(root, proposed_commit, *, introduced=...)` in
      `src/ethos/adapters/repo/commit/signature.py` and register
      `commit_range_superseded_history` in `src/ethos/contracts/codes/gaps.toml`. Done when a
      proposed commit that introduces a superseded mapping key beyond the accepted prefixes
      blocks with the gap, and a commit on the repaired history passes.
- [x] 2.2 Call it at the start of `_admitted_range` with the range's own introduced set.
      Regression tests in the same file: a merge re-importing pre-repair lane history into the
      repaired head blocks with the superseded-history gap (history repair and plain identity
      repair), and a commit on the repaired head passes.

## 3. Changelog and closeout

- [x] 3.1 Add two lines to `CHANGELOG.md` under Unreleased, Fixed.
- [x] 3.2 Independent review of the whole change before landing; each model review finding is
      answered in code or in its triage. The lane's code was read by model reviews, each
      triaged: `f60902482..11e7f355e` (1 comment), `11e7f355e..622206c06` (0), the patch of
      `2f38d7943..39592d5b0` read on `f60902482` (1 comment), `39592d5b0..9df2eecc1` (4),
      `9df2eecc1..4ee7801d4` (3), `4ee7801d4..c775104dd` (2) and `c775104dd..4c7c483e0` (0);
      `review-chain.py` exits 0 covering through `4c7c483e0`, and each triage sits in
      `proof/review-*.triage.md`.

## Workflow follow-up

- The Change is archived and the full proof passes on the archived head. It is no task box: a box
  that only the proof can tick would keep the Change from its archive.
