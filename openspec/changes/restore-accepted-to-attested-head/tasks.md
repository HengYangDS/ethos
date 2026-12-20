# Tasks

## 1. Gap codes and the restore evidence owner

- [x] 1.1 Register the accepted-restore gap codes (`accepted_head_already_attested`,
      `accepted_restore_accepted_root_required`, `accepted_restore_actor_mismatch`,
      `accepted_restore_actor_required`, `accepted_restore_coordinates_mismatch`,
      `accepted_restore_effect_binding_invalid`, `accepted_restore_effect_evidence_missing`,
      `accepted_restore_evidence_invalid`, `accepted_restore_head_mismatch`,
      `accepted_restore_in_progress`, `accepted_restore_no_attested_head`,
      `accepted_restore_plan_mismatch`, `accepted_restore_ref_drift`) in
      `src/ethos/contracts/codes/gaps.toml`, and let the `accepted_` family cover
      `accepted_restore_<gap>:<path>` and `accepted_restore_worktree_sync_failed:<path>`. Done when
      the gap-registry architecture tests pass.
- [x] 1.2 Add `src/ethos/adapters/repo/commit/accepted_restore.py` owning the attested-head
      selection (`_accepted_head` coordinates confirmed by `accepted_provenance`, latest by closing
      `issued_at`, ties by Attestation id), the coordinates, and the plan compiled by
      `compile_observed_git_effect` with operation `accepted.restore`. Done when unit tests select
      the latest attested head over an earlier one and over a completed signature repair, refuse
      with no attested head, and refuse a head that already has provenance.
- [x] 1.3 Add the pre-effect record `effect:accepted-restore` (coordinates, plan, `plan_digest`,
      one record per coordinates) and the validation that the hook and apply share. Done when a
      unit test accepts the recorded plan for `(old, new)` and its reversal and refuses a missing
      or mismatched record.

## 2. Hook admission

- [x] 2.1 Add `accepted_restore_ref_report` to `src/ethos/adapters/admission/ref_move_policy.py`
      and chain it in `git_admission.ref_move_admission_report` and the installed hook's
      prepared-phase report (`adapters/repo/hook/admission.py`) beside
      `signature_repair_ref_report`, claiming the intent under operation `accepted.restore` and
      returning `None` for any other intent without consuming it. Done when unit tests show the
      recorded restore move passes by the real hook, its reversal passes only before the
      `effect:git-ref-update` record exists and blocks with
      `accepted_restore_effect_binding_invalid` after it, a missing or mismatched record blocks
      with `accepted_restore_effect_evidence_missing` or `accepted_restore_effect_binding_invalid`,
      a raw rewrite to the attested head is refused by the installed hook, and an accepted move to
      another head still blocks with `accepted_advance_not_candidate_validated`.

## 3. Command, adapter and catalog

- [x] 3.1 Add `RestoreAcceptedRequest` and `RESTORE_ACCEPTED` (`lane.restore-accepted` with
      preview and apply modes) to `src/ethos/contracts/operations/lane_repair.py`, the catalog
      implementation rows, and `restore_lane_accepted` in `src/ethos/application/lane/repair.py`,
      calling `restore_accepted` in `src/ethos/adapters/mutation/accepted/restore.py`. Done when
      the operation catalog and command-reference structure tests pass.
- [x] 3.2 Preview: resolve the accepted ref, require the unattested current head and an attested
      head, list bound worktrees with `worktree_sync_gap`, and return the coordinates and next
      apply command without writing. Done when CLI and unit tests show a pass report with the
      coordinates, and refusals for an accepted ref at neither head (`accepted_restore_ref_drift`),
      an already attested head, no attested head, and a mismatched `--expect-head`.
- [x] 3.3 Apply: require `authorize`, recompute under a state lock, record `effect:accepted-restore`
      once, run `execute_git_effect`, sync bound worktrees, and report `previous_head`, `head` and
      the Attestation. A rerun at the moved head resumes the remaining worktree syncs from the
      recorded restore and effect without recording either again; a failed sync reports
      `partial_transition` with the resume command. Done when integration tests on a fixture
      repository move the accepted ref from the unattested commit to the attested head, sync a
      linked worktree, record the Attestation, refuse a second apply with
      `accepted_head_already_attested`, resume after a failed sync with one restore and one effect
      record, and report `accepted_restore_in_progress` while the state lock is held.
- [x] 3.4 Add `effect:accepted-restore` to `_RECORD_HOLDERS` in
      `src/ethos/adapters/repo/attestation_lifetime.py` with lineage `accepted:<attested>`. Done
      when the lifetime test returns `("lineage", "accepted:<attested>")` for the record.

## 4. Documentation and closeout

- [x] 4.1 Describe `ethos lane restore-accepted` in `docs/reference/command-plane.md`, regenerate
      `docs/reference/commands.md` with `python -m ethos.surface.cli.reference`, and set
      `defects/accepted-ref-no-recovery-to-attested-head.md` to `state: "closed"`. Done when the
      command-reference and documentation tests pass.
- [ ] 4.2 Answer one independent review of the Change's code, archive the Change, and land it.
      Done when the findings are answered in code or in this design and `openspec validate` and
      the archive succeed.
