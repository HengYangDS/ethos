# Tasks

## 1. One rule in one place

- [x] 1.1 Give the gate model the string floors of `system/schemas/kernel/gate.schema.json`. Done
      when a test finds the same floors in both and fails on the model as it was. The case failed on
      eight names and two lists of the earlier model.
- [x] 1.2 Admit a generator record only with a SHA-256 digest and hash the script through
      `file_sha256`. Done when a test with an unreadable script and an empty digest reports the
      script and fails on the code as it was. The case reported nothing on the earlier code.
- [x] 1.3 Let a format root without a trailing slash admit only that file. Done when a test with
      `.gitlab-ci.yml.bak.yml` reports it and fails on the code as it was. The case missed the
      second file on the earlier code; the whole tree still passes the gate.

## 2. A proof that can no longer land

- [x] 2.1 Ask in the gate graph's loop whether the run is still wanted, and end the running gates
      when it is not. Done when a test with a running gate ends within its bound. The case ends a
      30-second child process about a second after it starts; it failed without the callback.
- [x] 2.2 Pass the lane's candidate question from the proof slot's admission to the graph. Done when
      a full proof whose candidate moves reports `candidate_base_stale`, records nothing and leaves
      the slot free. The case moves the candidate while a gate runs: it ends in seconds, and ran to
      its end without the change.
- [x] 2.3 Record the user-visible fixes under `[Unreleased]` in `CHANGELOG.md`. Three entries.

## 3. Review

- [ ] 3.1 One independent review of the whole Change, its findings answered in code or in the
      design.

## Workflow follow-up

- Archive the Change, prove the archived head, publish the proposal refs, land, publish `dev` and
  `main` to both forges, and retire the proposal refs and the lane.
