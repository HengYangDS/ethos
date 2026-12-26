# Proposal

## Why

A push into a repository with a large Attestation set is refused by its own timeout. The
pre-push hook's admission runs `ethos.adapters.repo.hook.protocol.execute_hook` →
`admission.admit_hook` without entering `invocation_scope()`, unlike the reference-transaction
hook path. Without that scope `invocation_fact` never caches, so `read_attestation_set`
re-validates every member of the Attestation set for every ref the push updates.

DDWG reported on 2026-12-27 (its history rebuild, DR-0013 step 3, on 0.3.0-beta.1): one tag
push to GitLab took 134 s in the hook; a profile counted `read_attestation_set` 11 times for
187 s, each time validating all 1880 members (20,680 `Attestation.model_validate_json` calls).
The publication push timeout is `seconds("git_history") + 2 * admission_seconds` ≈ 120 + 5 s
(`src/ethos/adapters/mutation/publication/execution.py:72`), so v4.0.0's GitHub push (124.5 s)
and v4.0.1's GitLab push (125.66 s) timed out and the refs did not arrive.

## What Changes

- `src/ethos/adapters/repo/hook/protocol.py`: the pre-push hook's admission runs inside
  `invocation_scope()`, as the reference-transaction hook path already does, so one hook process
  validates the Attestation set once and shares its immutable reads across the pushed refs.
- `defects/prepush-hook-revalidates-attestation-set.md`: a closed entry records the defect and
  its repair.
- No requirement changes; `skip_specs: true` applies.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

- One hook path: pre-push admission (caching only within one hook process; read-only).
- The `invocation_fact` caches are the same ones the CLI and the reference-transaction hook use.
