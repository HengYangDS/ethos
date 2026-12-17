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
- [ ] 3.2 Independent review of the whole change before landing; proof and landing per ETHOS.
