# Tasks

## 1. Gap codes and the restore evidence owner

- [ ] 1.1 Register `accepted_restore_ref_missing`, `accepted_head_already_attested`,
      `accepted_restore_no_attested_head`, `accepted_restore_head_mismatch`,
      `accepted_restore_effect_evidence_missing`, `accepted_restore_effect_binding_invalid` and
      `accepted_restore_worktree_sync_failed` in `src/ethos/contracts/codes/gaps.toml`, each with
      its repair. Done when the gap-registry architecture tests pass.
- [ ] 1.2 Add `src/ethos/adapters/repo/commit/accepted_restore.py` owning the attested-head
      selection (`_accepted_head` coordinates confirmed by `accepted_provenance`, latest by closing
      `issued_at`, ties by Attestation id), the coordinates, and the plan compiled by
      `compile_observed_git_effect` with operation `accepted.restore`. Done when unit tests select
      the latest attested head over an earlier one and over a completed signature repair, refuse
      with no attested head, and refuse a head that already has provenance.
- [ ] 1.3 Add the pre-effect record `effect:accepted-restore` (coordinates, plan, `plan_digest`,
      one record per coordinates) and the validation that the hook and apply share. Done when a
      unit test accepts the recorded plan for `(old, new)` and its reversal and refuses a missing
      or mismatched record.

## 2. Hook admission

- [ ] 2.1 Add `accepted_restore_ref_report` to `src/ethos/adapters/admission/ref_move_policy.py`
      and chain it in `git_admission.ref_move_admission_report` beside `signature_repair_ref_report`,
      claiming the intent under operation `accepted.restore` and returning `None` for any other
      intent without consuming it. Done when a unit test drives a real reference-transaction hook:
      the recorded restore move passes, the same move without the record blocks, and an accepted
      move to any other unattested head still blocks with `accepted_ref_move_not_fast_forward`.

## 3. Command, adapter and catalog

- [ ] 3.1 Add `RestoreAcceptedRequest` and `RESTORE_ACCEPTED` (`lane.restore-accepted` with
      preview and apply modes) to `src/ethos/contracts/operations/lane_repair.py`, the catalog
      implementation rows, and `restore_lane_accepted` in `src/ethos/application/lane/repair.py`,
      calling `restore_accepted` in `src/ethos/adapters/mutation/accepted/restore.py`. Done when
      the operation catalog and command-reference structure tests pass.
- [ ] 3.2 Preview: resolve the accepted ref, require the unattested current head and an attested
      head, list bound worktrees with `worktree_sync_gap`, and return the coordinates and next
      apply command without writing. Done when CLI and unit tests show a pass report with the
      coordinates, and refusals for a missing ref, an already attested head, no attested head, and
      a mismatched `--expect-head`.
- [ ] 3.3 Apply: require `authorize`, recompute under a state lock, record `effect:accepted-restore`
      once, run `execute_git_effect`, sync bound worktrees, and report `previous_head`, `head` and
      the Attestation. Done when an integration test on a fixture repository moves the accepted
      ref from the unattested commit to the attested head, syncs a linked worktree, records the
      Attestation, and refuses a second apply with `accepted_head_already_attested`.
- [ ] 3.4 Add `effect:accepted-restore` to `_RECORD_HOLDERS` in
      `src/ethos/adapters/repo/attestation_lifetime.py` with lineage `accepted:<attested>`. Done
      when the lifetime test ends the record when the attested head's objects are absent and keeps
      it while present.

## 4. Documentation and closeout

- [ ] 4.1 Describe `ethos lane restore-accepted` in `docs/reference/command-plane.md`, regenerate
      `docs/reference/commands.md` with `python -m ethos.surface.cli.reference`, and set
      `defects/accepted-ref-no-recovery-to-attested-head.md` to `state: "closed"`. Done when the
      command-reference and documentation tests pass.
- [ ] 4.2 Answer one independent review of the Change's code, archive the Change, and land it.
      Done when the findings are answered in code or in this design and `openspec validate` and
      the archive succeed.
