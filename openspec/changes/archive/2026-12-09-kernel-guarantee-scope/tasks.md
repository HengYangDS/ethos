# Tasks

## 1. Invariant map

- [x] 1.1 Give gap registry rows an optional `guards` array of requirement titles and `GapRecord`
      the matching key; give each guarding code that is registered only through a family prefix a
      row of its own, and name in `guards` every requirement each guarding code keeps. Done when
      the registry loads every row and the registry tests pass. (In `031a2acd2`: 20 codes that a
      test names carry `guards`; no guarding code was registered only by a family; the codes of
      section 2 gain `guards` with their tests.)
- [x] 1.2 Extend the registry test to read accepted requirement titles through
      `openspec show <spec> --type spec --json` and to refuse a `guards` title that no accepted
      requirement carries and a guarding code that no test file names, each failure naming the code
      (and the title). Done when the test passes on the head, fails on a row with an unknown title
      and on a code that no test names, and its added time is measured against the architecture
      tests' bound. (In `031a2acd2`: 13 passed in 2.64 s with 13 OpenSpec reads; the architecture
      tests pass, 43 files.)
- [x] 1.3 Give `guards` to the guarding codes that tests exercise but no test file names
      (`publication_plan_invalid`, `publication_push_failed`, `remote_publication_receipt_missing`),
      and make the test that catches each name it exactly. Done when the registry tests pass and a
      run with each refusal removed fails that test. (Found while writing 3.3: removal runs had
      caught these 3 of the 21 codes that no test named.)

## 2. Refusal tests

- [x] 2.1 Test the refusal of `publication_commit_peel_mismatch` and
      `publication_source_verifier_mismatch` in `src/ethos/contracts/publication.py`. Done when each
      code's row names the requirements it guards, a run with each refusal removed fails the new
      test, and the touched test files stay within 500 lines and the test budget.
- [x] 2.2 Test the refusal of `publication_local_ref_observation_unknown` in
      `src/ethos/adapters/mutation/publication/retirement.py`. Done when each code's row names the
      requirements it guards, a run with each refusal removed fails the new test, and the touched
      test files stay within 500 lines and the test budget. Evidence: the `show-ref` failure branch
      is shadowed (`ref_head` returns the null object for a failed read, so the later `not head`
      check raises the same code); the removal run of that later check fails the test, and of the
      earlier branch changes nothing.
- [x] 2.3 Test the refusal of `publication_policy_unreadable` in
      `src/ethos/adapters/admission/publication.py`. Done when each code's row names the
      requirements it guards, a run with each refusal removed fails the new test, and the touched
      test files stay within 500 lines and the test budget.
- [x] 2.4 Test the refusal of `publication_proof_binding_missing`,
      `publication_review_proof_unexpected` and `publication_source_identity_drift` in
      `src/ethos/adapters/mutation/publication/execution.py`. Done when each code's row names the
      requirements it guards, a run with each refusal removed fails the new test, and the touched
      test files stay within 500 lines and the test budget.
- [x] 2.5 Test the refusal of `publication_proof_commitment_mismatch` in
      `src/ethos/adapters/mutation/publication/request.py`. Done when each code's row names the
      requirements it guards, a run with its refusal removed fails the new test and the touched test
      files stay within 500 lines and the test budget.
- [x] 2.6 Test the refusal of `publication_remote_probe_required` and
      `publication_target_ref_required` in `src/ethos/application/publication/request_gaps.py`. Done
      when each code's row names the requirements it guards, a run with each refusal removed fails
      the new test, and the touched test files stay within 500 lines and the test budget.
- [x] 2.7 Test the refusal of `publication_topology_peer_capabilities_invalid`,
      `publication_topology_peer_ci_surface_without_capability` and
      `publication_topology_peer_git_remote_invalid` in
      `src/ethos/repository/release/publication.py`. Done when each code's row names the
      requirements it guards, a run with each refusal removed fails the new test, and the touched
      test files stay within 500 lines and the test budget.
- [x] 2.8 Test the refusal of `plan_not_admitted` in `src/ethos/application/proof/operation.py`.
      Done when each code's row names the requirements it guards, a run with each refusal removed
      fails the new test, and the touched test files stay within 500 lines and the test budget.
- [x] 2.9 Test the refusal of `proof_commitment_missing` in
      `src/ethos/adapters/mutation/lane_retirement/linked_effect.py`. Done when each code's row
      names the requirements it guards, a run with each refusal removed fails the new test, and the
      touched test files stay within 500 lines and the test budget.
- [x] 2.10 Test the refusal of `proof_attestation_head_mismatch` in
      `src/ethos/adapters/mutation/proof_record.py`. Done when each code's row names the
      requirements it guards, a run with each refusal removed fails the new test, and the touched
      test files stay within 500 lines and the test budget.
- [x] 2.11 Test the refusal of `proof_floor_empty` in `src/ethos/repository/policy/gates.py`. Done
      when each code's row names the requirements it guards, a run with each refusal removed fails
      the new test, and the touched test files stay within 500 lines and the test budget.
- [x] 2.12 Test the refusal of `protected_lane_prewrite_blocked` in
      `src/ethos/adapters/admission/prewrite.py`. Done when each code's row names the requirements
      it guards, a run with each refusal removed fails the new test, and the touched test files stay
      within 500 lines and the test budget.

## 3. Contract and records

- [x] 3.1 State the guaranteed scope and the three classes in the trust-kernel paragraph of the
      contract's "Product" section, and reword each passage that promises an extension as kernel,
      keeping its kernel sentence. Done when the documentation gates pass and no section title or
      invariant number changed.
- [x] 3.2 Leave the open Change `gap-code-literals` its whole scope: this Change gives no code a
      row, because each guarded code already had one. Done when
      `openspec validate gap-code-literals --strict` passes.
- [x] 3.3 Add the changelog line (`CHANGELOG.md`, Changed). Done when the static pre-check passes on
      the head.
