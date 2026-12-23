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
     acceptance purpose once its plan passes. A current admitted proof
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
   - Its remedy is a new commit: the two proofs live as long as their HEAD.
3. **A proof answers only for the commit's own content.**
   - The run asks admission only while the worktree and the index equal the commit, by the same
     fence that guards the gates. Otherwise the gate run is reached and refuses the source.
   - A scope other than `repository` or a selection of gates is not answered either; the gate run
     judges it.
4. **Outside a Work Lane, reuse reads the proof as publication does.**
   - Publication, closeout and reference moves admit a proof after its lane retired. Reuse asks the
     same question there; asking the lane's question would run the gates again and record the second
     proof that publication then reads as `contradiction`.
   - In a Work Lane it asks the lane's question, so a new Lease holder can still supersede the
     proofs of the earlier one.
   - Superseded retirement from the accepted root asks the same question as reuse. It asked the
     lane's, and a run there would now report the retired lane's proof and record none for it.
5. **The question is asked again when the answer may have changed.**
   - A full proof can wait an hour for the slot and then run its gates for longer. It asks once more
     when it holds the slot, and once more before it records.
   - **Considered:** a compare-and-record step inside the Attestation set. Rejected for this Change:
     it would put proof admission inside the store that every Attestation uses.
6. **Other admission gaps do not stop the run.**
   - Gaps that name a missing, old-policy or unavailable remote proof (for example
     `proof_not_proven`, `proof_attestation_repository_policy_mismatch`) keep today's behavior:
     the gates run and one proof is recorded.

## Risks / Trade-offs

- A session that expected `--execute` to re-run gates always now gets the admitted proof when
  one matches; `state=proven` and `data.reused_attestation` name that outcome. A fresh run of
  every gate remains available without an Attestation as `ethos prove --host --execute --full`.
- Two runs that both pass the last question before either records still leave two proofs. The proof
  slot lets one full proof of a repository run at a time, so the second asks after the first has
  recorded, unless the first takes longer to record than the second takes to run its gates. A run
  without `--full` takes no slot, so two of them can meet in that window more easily.
- A second live Work Lane at the same HEAD still needs its own proof, and that pair contradicts.
- Two proofs that were admitted before this change still contradict; this change prevents new
  pairs and names the state, and does not add a release verb.

## Migration Plan

None: no stored schema changes; existing proof records remain readable.
