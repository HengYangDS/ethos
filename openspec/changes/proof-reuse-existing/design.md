# Design

## Context

`_prove` in `src/ethos/application/proof/operation.py` compiles the plan, runs its gates and, on
an executed passing run, issues one proof Attestation and records it through
`persist_proof_attestation`; `record_attestations` unions the member into the Attestation set. The
run never reads the current proof set before its gates.

`_admitted_proofs` in `src/ethos/adapters/mutation/proof_admission.py` admits the current proofs
of one exact HEAD. Among valid proofs it compares bindings and `_assertion_digest`, which includes
the verifier; two proofs of one HEAD by different verifiers are `contradiction`. The proof has the
`head` lifetime (`attestation_lifetime._RECORD_HOLDERS`), so both members stay current while the
HEAD is selected, and `ethos attestation release` refuses them with
`attestation_release_product_lifetime`.

## Goals / Non-Goals

**Goals:**

- An executed proof on a HEAD that already admits a proof of the same Commitment and policy
  reports that proof without running gates or recording a second one.
- A HEAD whose current proofs already contradict reports `contradiction` without recording more.

**Non-Goals:**

- Changing the contradiction rule, the proof lifetime or `ethos attestation release`.
- Changing the preview form's `full_proof_requires_execute` state.
- Proving a different Commitment or policy than the admitted proof carries.

## Decisions

1. **Reuse after planning, before the gates.**
   - An executed `_prove` asks proof admission for the current HEAD with the request's Change and
     acceptance purpose after `_admitted_plan` returns a passing plan. A current admitted proof
     whose `commitment_digest` and `policy_digest` equal the plan's inputs answers the run: the
     result is `state=proven` with that Attestation, no gate runs and nothing is recorded.
   - **Rests on:** admission already requires the proof to bind the current policy, source intent,
     repository identity and required floor; the binding equality limits reuse to this plan's
     Commitment and policy rather than another Change's proof of the same HEAD.
   - **Considered:** recording the new proof only when no equivalent member exists. Rejected: the
     gates would still run and the result would report a proof this verifier did not make.
2. **A contradicted HEAD stops before the gates.**
   - When admission reports `contradiction` for the HEAD, the executed request returns `block`
     with that gap and records nothing, instead of adding a third proof to a contradictory set.
   - **Rests on:** `proof_admission` treats the current proof set as the authority for the HEAD;
     another proof does not resolve a contradiction.
3. **Other admission gaps do not stop the run.**
   - Gaps that name a missing, old-policy or unavailable remote proof (for example
     `proof_not_proven`, `proof_attestation_repository_policy_mismatch`) keep today's behavior:
     the gates run and one proof is recorded.

## Risks / Trade-offs

- A session that expected `--execute` to re-run gates always now gets the admitted proof when
  one matches; `state=proven` and `data.reused` name that outcome, and the proof's identity is
  reported.
- Two proofs that were admitted before this change still contradict; this change prevents new
  pairs and names the state, and does not add a release verb.

## Migration Plan

None: no stored schema changes; existing proof records remain readable.
