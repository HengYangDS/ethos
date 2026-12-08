# Tasks

## 1. A failed peer read is read again

- [x] 1.1 Read a peer again in `src/ethos/adapters/mutation/publication/observation.py` when a read
      exits non-zero, after 2, 4 and 8 seconds while the pause fits inside `timeout.git_seconds`,
      and state the number of reads in a failure. Done when
      `tests/unit/cli/land/publication/test_namespace_listing.py` passes its cases for a read that
      succeeds the third time, a bound that leaves room for two reads, and the count of reads for a
      timeout (1), a non-zero exit (4) and a malformed advertisement (1).
- [x] 1.2 Keep the suite from waiting the pauses: the process fixture in `tests/conftest.py`
      replaces the pause, and the fault matrix of
      `tests/unit/cli/land/publication/test_admission.py` repeats each fault. Done when the
      publication test modules pass with their usual durations.
- [x] 1.3 Answer the independent review: a further read that times out keeps the refusal before
      it, no read starts after a pause that leaves no time, and the tests run on a fake clock.
      Done when `tests/unit/cli/land/publication/test_namespace_listing.py` passes a refusal
      followed by a cut read (reason, exit 128, two reads) and four reads timed 30, 28, 24 and 16
      seconds, the fault matrix of `tests/unit/cli/land/publication/test_admission.py` counts four
      reads for a non-zero exit and one for every other fault, and
      `tests/unit/cli/land/publication/test_recovery.py` publishes after the read that follows a
      push exits non-zero once, and fails with the pauses removed.
- [x] 1.4 Answer the second independent review: the observation ends no later than the
      enclosing command scope (`command_deadline` in `src/ethos/adapters/process.py`), the
      re-read test records each pause and covers that scope and a read that cannot start, and
      the publication test refuses the read-back of the proposal ref. Done when
      `tests/unit/cli/land/publication/test_namespace_listing.py` and the publication test pass
      and the re-read test fails with the check that a pause fits removed.

## 2. Requirement text and records

- [x] 2.1 Restate "Remote publication observations preserve epistemic state" in the delta of
      `repository-governance`. Done when strict validation accepts the Change.
- [x] 2.2 Close `defects/publication-ends-unknown-on-one-failed-read-back.md` with the repair and a
      corrected workaround, and add the changelog entry (`CHANGELOG.md`). Done when the
      documentation gates pass on the head.

## 3. Lane only

- [ ] 3.1 Pass the readiness tier at the lane head. Done when it passes on the committed head.
