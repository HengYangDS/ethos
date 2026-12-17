# Tasks

## 1. History repair walk accepts reachable replacements

- [ ] 1.1 In `observe_history_repair_mapping`, load the payload of a mapped commit that is not
      already in `payloads` by reading that commit object, keeping the existing payload equality
      check. Done when a repair whose replacement is already an ancestor of `old` validates and a
      changed payload still fails.
- [ ] 1.2 Add a regression test in `tests/unit/mutation/test_history_repair.py` (or the commit
      history tests) with a mapping whose replacement descends from `old`, failing on the current
      head with `history_repair_unselected_object_changed` and passing after 1.1.

## 2. Commit range admission refuses superseded history

- [ ] 2.1 Add `superseded_history_gaps(root, proposed_commit)` in
      `src/ethos/adapters/repo/commit/integration.py` and register
      `commit_range_superseded_history` in `src/ethos/contracts/codes/gaps.toml`. Done when a
      proposed commit whose ancestry holds a corrected commit of a completed repair blocks with
      the gap, and a commit on the repaired history passes.
- [ ] 2.2 Call it at the start of `_admitted_range`. Add regression tests: a merge of the repaired
      head into a lane built on the pre-repair history blocks (merge continue path or direct
      report), and the rebased lane on the repaired head passes.

## 3. Changelog and closeout

- [ ] 3.1 Add two lines to `CHANGELOG.md` under Unreleased, Fixed.
- [ ] 3.2 Independent review of the whole change before landing; proof and landing per ETHOS.
