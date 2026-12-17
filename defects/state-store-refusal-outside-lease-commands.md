---
title: >-
  A state store that cannot be read escapes as an exception from current authority, landing, proof
  and the retained-topic rename, with no registered code
state: "open"
since: "v0.2.0-beta.15"
workaround: >-
  None in the product. Retry once the store is readable; for a schema mismatch, `ethos hook
  install --root <root> --json`.
---

Found by reading the source; no run has reproduced it yet. The Lease commands name a store that
refuses them (`lease_store_unavailable:<branch>`, with the sqlite condition as the only
diagnostic). These paths read the same store and keep their earlier handling:

- `observe_current_authority` (`adapters/admission/current/authority.py`) reads
  `leases_by_branch` outside any `try`. `merge._authority` calls it outside any handler, and
  `carrier_edit` calls it, through `_authority_gaps`, inside a handler that catches only
  `OSError`, `ValueError` and `subprocess.SubprocessError`.
- `landing._candidate_plan` reads the store; neither of its callers, `apply_land_to_candidate`
  and `candidate_transition_readiness`, catches `sqlite3.Error`.
- `proof._assert_proof_issuance_currentness` reads the store for `issue_proof_attestation`,
  whose caller in the proof operation, `_apply_proof_effect`, catches only `ValueError`.
- `branch_roles.rename_retained_topic` migrates the Lease in the store inside a handler that
  catches only `OSError`, `TypeError` and `ValueError`.
- `land.closeout.land_next_action` answers `ethos prove --json` for a `state_schema_*` gap, a
  step that cannot succeed while the schema is wrong.
- `lease.acquisition._refusal` reports an `OSError` that is not the store's by
  `refused_gaps(error)`, which yields the class name or the error's own text, not a registered
  code.
- The console's command boundary catches `ProcessExecutionError`, `ValueError` and
  `RuntimeError`, not `sqlite3.Error`, so such an error ends the command with a traceback.

The repair belongs to one owner of a store refusal across these paths, as the Lease commands have
one, with a registered code, a bounded diagnostic and a step that can succeed.
