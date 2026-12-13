## 1. The declared statuses

- [x] 1.1 Declare the four decision statuses as the table `[documents.decision_status]` in
  `src/ethos/contracts/paradigm/paradigm.toml`, keyed by name, each with `in_force` and, for
  `superseded`, `requires = "superseded_by"`, read by a `DecisionStatus` model held by
  `DocumentConventions`. Done when the paradigm loads with the four statuses.

## 2. The validator

- [x] 2.1 Make `decision_record_gaps` read the declared statuses: an undeclared status or a state
  other than `canonical` stays `docs_decision_status_invalid`, a missing required relation is
  `docs_decision_relation_missing:<path>:<key>`, and the section and rationale checks run only for a
  status in force. Done when the cases of 2.2 pass and every existing case in
  `tests/unit/governance/validation/test_decision_identity.py` passes unchanged.
- [x] 2.2 Add cases: each of the four statuses passes with its obligations met; `superseded` without
  `superseded_by` blocks; a `superseded` record with one section passes; a `rejected` record without
  a section blocks; a `deprecated` record with execution content blocks. Done when they pass with
  the validator of 2.1, and the passing cases of `superseded`, `deprecated` and `rejected` fail on
  the released validator.

## 3. Readers

- [ ] 3.1 Add the changelog line under `[Unreleased]` naming the statuses the engine now reads. Done
  when `CHANGELOG.md` holds it and the docs gates pass.
