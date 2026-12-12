# Design

## Context

The proposal names four spent proofs. Three of their causes can be read in seconds at the proof's
start, and each one has its owner in the code:

- The residue policy is `ethos.adapters.gates.generated_artifacts:generated_artifact_gate_report`
  (catalog ID `provider.generated-artifacts`). The gates `repository-audit` and
  `generated-artifacts` declare it in `system/repository-gates.toml`. The proof's context
  (`_proof_context` in `src/ethos/application/proof/operation.py`) reads
  `ethos.domain.status:audit_for_root`, the other provider of `repository-audit`, and not this one.
  On the lane's tree the report took 1.6 seconds of wall time.
- The Lease is `resolution.authority.lease`, with `lease_state` and `expires_at`, and
  `resolution.authority.required` says whether the root is a work lane that needs one. A Lease
  lasts one day from its start or renewal (`timedelta(days=1)` in the lease acquisition). A full
  proof waits for its repository's slot at most `timeout.admission_seconds` (3,600 by default) and
  each gate runs at most its deadline, `gate_timeout` in `src/ethos/adapters/gates/runner.py`: the
  gate's own `timeout_seconds` or `timeout.gate_seconds` (600 by default). ETHOS's
  `unit-architecture` declares 7,200.
- A Change's completeness is read by the archive verb (`_archive_readiness` in
  `src/ethos/adapters/mutation/lane_lifecycle/archive/command.py`): the lifecycle observation holds
  one row, named for the Change, with no remaining task.

`tool-survey` was run before this design for "a full proof's start check of the Lease, residue and
archive". The deployed Skills, the library, the market and the installed CLIs hold nothing that
reads ETHOS's own proof state; the owners above are the product's own and are reused.

## Goals / Non-Goals

**Goals**

- A full proof does not spend its gates, or its place in the queue, on residue that its gates will
  refuse.
- The proof names, before its gates, a Lease that would void it and an archive that would make a
  second proof unnecessary.
- One test no longer depends on the group of the temporary directory.

**Non-Goals**

- A refusal for the Lease (see the open question).
- A prediction of how long a proof will run. The horizon below is a bound of the proof's waits, not
  an estimate of its length.
- Running the whole `repository-audit` gate early, or adding the residue provider to the audit that
  `ethos status` and every other caller read.

## Decisions

1. **One reader at the start of a full proof.** A new module, `src/ethos/application/proof/start.py`,
   returns what a full proof's start found: the gaps that refuse it, the notes, and the next action
   that its preview names. The proof operation calls it after the plan is admitted and before the
   readiness gates and the admission, in preview and in execution alike, for every proof with
   `--full`. A result with gaps is refused where the plan is admitted, before any gate. Its pure
   parts take the Lease, the horizon and the clock as arguments, so they are tested without a
   repository. The proof's next actions move from `operation.py` to `report.py`, beside the scope
   binding they read, because `operation.py` stood at the 500-line ceiling before this Change.
2. **Residue through the gate's own provider.** When a planned gate declares a provider whose
   catalog ID is `provider.generated-artifacts` (the declared names are normalized with
   `provider_id`), the reader runs `generated_artifact_gate_report` on the root and its
   `required_gaps` refuse the proof. The codes are the ones the gate gives on the same tree, so a
   tree that the gates accept is accepted here and no tree that passes today is refused. A focused
   proof that plans neither gate runs nothing. Rejected: adding the provider to `_proof_context`'s
   audit, which would change the audit for `ethos status` and every caller.
3. **The Lease horizon is the proof's bounded waits.** The note is reported when
   `authority.required`, the Lease is `valid`, and its `expires_at` is earlier than now plus
   `timeout.admission_seconds` plus the longest `gate_timeout` among the planned gates. That is
   the longest a proof can wait for its slot and then for its slowest gate; gates that run one
   after another can take longer, so the note is a lower bound and its absence is no promise. The
   horizon for ETHOS is 3,600 + 7,200 seconds, three hours, and a renewal gives a day, so the note
   can always be cleared. The preview names `ethos lane lease renew --root <repo> --json`. It is a
   note and not a gap because DR-0029 froze the law from 0.2.0-beta.11 to 0.2.0: a new refusal rule
   needs the owner's word, as DR-0038's exception did. Rejected: a horizon from the durations of
   past proofs, which is state the product does not own as a contract.
4. **The archive note is the proof's, not the landing's.** When the resolution's one Change row
   has no remaining task, the proof reports a note and its preview names
   `archive_recovery_command(change, head)`, the archive verb's own continuation. The retrospective
   that found the cause proposed the note for `ethos land`'s preview. By then the proof has been
   spent and the archive commit needs a proof of its own either way; in the proof's preview, the
   archive comes before the only proof. `ethos land` could read the same predicate later; it is not
   built here. The note is not a refusal: a Change may be archived in another lane, or proved before
   its archive on purpose.
5. **One completeness predicate.** `complete_change(openspec)` in
   `src/ethos/adapters/openspec/archive_readiness.py` returns the name of the one Change row with no
   remaining task, or an empty string. The archive verb's readiness keeps its gaps exactly: it adds
   `openspec_change_incomplete:<id>` when the lifecycle is observed and the predicate does not name
   the Change, and when no lifecycle is observed and no other gap is present.
6. **The preview names one next action.** When the preview's only gap is
   `full_proof_requires_execute`, its next action is the Lease renewal if the Lease note is present,
   else the archive if the archive note is present, else the existing one. A renewal comes first
   because the archive verb needs a live Lease too. An executed proof keeps its own next action.
7. **The setgid case reads its mode back.** The case `(True, 0o2755, False)` of
   `test_an_original_verifies_by_its_write_and_execute_bits` reads the file's mode after `chmod` and
   skips with the reason "the platform dropped the setgid bit" when the bit is not set. Every other
   case runs as before.

## Risks / Trade-offs

- [The horizon is a lower bound.] A proof whose gates chain past the horizon can still lose its
  Lease. → The note names the horizon it used, so a reader can renew earlier.
- [A preview hours before the execution.] The Lease may have moved toward its end. → The executed
  proof reads the same note again at its start.
- [Another second at the start of every full proof.] 1.6 seconds measured on ETHOS's tree. → Only a
  full proof that plans a residue gate pays it.

## Open Questions

- Should the Lease note become a refusal of an executed full proof? Inside DR-0029's freeze this is
  the owner's decision; a refusal would arrive with its own Change and a decision record.
