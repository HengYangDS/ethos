# Design

## Context

See proposal.md. `_apply` (`src/ethos/adapters/mutation/accepted/signature.py`) builds the
RESULT with `repair_record(RESULT, coordinates, replacement=…, plan=plan.model_dump(),
plan_digest=plan.digest)`. `signature_plan(root, coordinates, new)` compiles a
`TransitionPlan` from the coordinates and the replacement; its facts carry
`signature_repair` = the coordinates, so the stored plan doubles the coordinates' size.
`validate_signature_result` and `completed_signature_repair` both recompile the expected
plan (`expected = signature_plan(...)`) and then compare the stored plan to it.

## Goals / Non-Goals

Goals: RESULT size close to the ATTEMPT; a retry of a refused repair fits under 1 MiB; old
records with the stored plan still validate.

Non-Goals: no bound change; no change to the rebuild RESULT (different predicate path);
no change to the evidence the ref hook checks.

## Decisions

**D1. RESULT stores the digest, not the plan.** The plan is a deterministic function of
the coordinates and the replacement; the record already binds both and carries the plan
digest on its envelope and in its body. The copy adds nothing a reader cannot recompile.

**D2. Readers recompile; a stored plan is still checked.** `validate_signature_result`
computes `expected = signature_plan(root, coordinates, new)`. If the body holds a plan it
must equal `expected` (old records); either way the envelope `plan_digest` and the body
`plan_digest` must equal `expected.digest`. `completed_signature_repair` does the same and
returns the recompiled plan.

**D2a. The weaker shape is accepted on purpose.** A RESULT whose body has no `plan` (or a
null one) is accepted on the digest binding alone: the coordinates and the replacement
are still bound by `signature_record_coordinates` and `validate_signature_coordinates`,
and the plan is deterministic from them, so the record no longer self-carries a plan copy
that a reader can compare field by field. The tamper cases that changed the stored plan's
actor, subject or repository no longer apply to a record that has no stored plan; the
digest cases (`plan_digest` on the envelope, `plan_digest` in the body) and a stored plan
that differs from the recompiled one (`plan_stored`) are refused instead.

## Risks / Trade-offs

- [A reader elsewhere expects `payload.body["plan"]` on a signature RESULT] -> searched:
  only the two readers above read it for this predicate; the rebuild RESULT (other
  subject) is untouched.

## Migration Plan

One lane. A revert restores the plan copy.
