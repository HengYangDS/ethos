# Design

## Context

The proposal names four spent proofs. Three of their causes can be read in seconds at the proof's
start, and each one has its owner in the code:

- The residue policy is `ethos.adapters.gates.generated_artifacts:generated_artifact_gate_report`
  (catalog ID `provider.generated-artifacts`). The gates `repository-audit` and
  `generated-artifacts` declare it in `system/repository-gates.toml`. The proof's context
  (`_proof_context` in `src/ethos/application/proof/operation.py`) reads
  `ethos.domain.status:audit_for_root`, the other provider of `repository-audit`, and not this one.
  Both gates are in the readiness tier, and a readiness tier that fails already ends a full proof
  before its admission, so residue costs an executed proof its readiness tier and the queue wait of
  the ticket that ran it. A preview, which a session reads before it queues, does not show it.
- `ethos land`, when it runs another build than the repository's installed runtime, runs that
  runtime's `prove --full --expect-head <head> --json` and refuses on any gap but
  `full_proof_requires_execute` (`predecessor_policy_gaps` in
  `src/ethos/adapters/mutation/proof_admission.py`). A gap added to a full proof's preview is
  therefore a refusal added to `land`.
- The Lease is `resolution.authority.lease`, with `lease_state` and `expires_at`, and
  `resolution.authority.required` says whether the root is a work lane that needs one. A Lease
  lasts one day from its start or renewal (`timedelta(days=1)` in the lease acquisition). A full
  proof waits for its repository's slot at most `timeout.admission_seconds` (3,600 by default) and
  each gate runs at most its deadline: the gate's own `timeout_seconds` or `timeout.gate_seconds`
  (600 by default), as `gate_timeout` in `src/ethos/adapters/gates/runner.py` applies it. ETHOS's
  `unit-architecture` declares 7,200.
- The admitted plan holds both facts the start needs: each node's command is the gate's execution
  identity (`gate_execution_identity` in `src/ethos/repository/policy/gates.py`), which for a
  provider gate is `provider` followed by its providers, and each policy row carries the gate's
  declared `timeout_seconds`.
- A Change's completeness is read by the archive verb (`_archive_readiness` in
  `src/ethos/adapters/mutation/lane_lifecycle/archive/command.py`): the lifecycle observation holds
  one row, named for the Change, with no remaining task.

No installed Skill, library or market entry, and no installed CLI, reads ETHOS's own proof state;
the owners above are the product's own and are reused.

## Goals / Non-Goals

**Goals**

- A session learns of residue from the full proof's preview, before it queues a ticket, and an
  executed full proof refuses residue before its readiness tier.
- The proof names, before its gates, a Lease that would void it and an archive that would make a
  second proof unnecessary.
- One test no longer depends on the group of the temporary directory.

**Non-Goals**

- A refusal for the Lease (see the open question).
- Any new gap in a full proof's preview, which `ethos land` would read as a refusal.
- A prediction of how long a proof will run. The horizon below is a bound of the proof's waits, not
  an estimate of its length.
- Running the whole `repository-audit` gate early, or adding the residue provider to the audit that
  `ethos status` and every other caller read.

## Decisions

1. **One reader at the start of a full proof.** A new module, `src/ethos/application/proof/start.py`,
   returns what a full proof's start found: the gaps that refuse it, the notes, and the next action
   that its preview names. The proof operation calls it where the plan is admitted, before the
   readiness gates and the admission, for every proof with `--full`, and refuses there when it
   returns gaps. It reads only the admitted plan, the resolution and the root, so it sees exactly
   the gates that will run; it does not resolve the gate policy again. The proof's next actions move
   from `operation.py` to `report.py`, beside the scope binding they read, because `operation.py`
   stood at the 500-line ceiling before this Change.
2. **Residue: a refusal when executed, a note in a preview.** When a planned node's execution
   identity names a provider whose catalog ID is `provider.generated-artifacts`
   (`identity_providers` beside `gate_execution_identity` reads the identity; `provider_id`
   normalizes legacy names), the reader runs `generated_artifact_gate_report` on the root. An
   executed full proof refuses with its `required_gaps`; they are the codes the gates give on the
   same root, and the tree fails those gates today, so no tree that passes is refused. A preview
   reports them in a note and adds no gap, because `ethos land` reads the preview's gaps
   (Context). Rejected: a gap in the preview, which adds a refusal to `land` against DR-0029's R14;
   adding the provider to `_proof_context`'s audit, which would change the audit for `ethos status`
   and every caller.
3. **The Lease horizon is the proof's bounded waits.** The note is reported when
   `authority.required`, the Lease is `valid` with a timezone-aware `expires_at`, and it ends
   earlier than now plus `timeout.admission_seconds` plus the longest deadline among the planned
   gates. The deadline rule is one function, `declared_timeout`, which `gate_timeout` and the reader
   both call. That sum is the longest a proof can wait for its slot and then for its slowest gate;
   gates that run one after another can take longer, so the note is a lower bound and its absence
   is no promise. The horizon for ETHOS is 3,600 + 7,200 seconds, three hours, and a renewal gives a
   day, so the note can always be cleared. It is a note and not a gap because DR-0029 froze the law
   from 0.2.0-beta.11 to 0.2.0: a new refusal rule needs the owner's word, as DR-0038's exception
   did. Rejected: a horizon from the durations of past proofs, which is state the product does not
   own as a contract.
4. **The archive note is the proof's, not the landing's.** When the resolution's one Change row
   has at least one task and none remaining, the proof reports a note. The retrospective that found
   the cause proposed the note for `ethos land`'s preview. By then the proof has been spent and the
   archive commit needs a proof of its own either way; in the proof's preview, the archive comes
   before the only proof. `ethos land` could read the same predicate later; it is not built here.
   The note is not a refusal: a Change may be archived in another lane, or proved before its
   archive on purpose. A Change without tasks gets no note, since nothing says its work is done.
5. **One completeness predicate.** `complete_change(openspec, *, with_tasks=False)` in
   `src/ethos/adapters/openspec/archive_readiness.py` returns the name of the one Change row with no
   remaining task, or an empty string; `with_tasks` also asks for at least one task. The archive
   verb calls it without `with_tasks` and keeps its gaps exactly: it adds
   `openspec_change_incomplete:<id>` when the lifecycle is observed and the predicate does not name
   the Change, and when no lifecycle is observed and no other gap is present.
6. **The preview names one next action.** When the preview's only gap is
   `full_proof_requires_execute`, its next action is the removal of the residue if the residue note
   is present, else the Lease renewal's preview, else the archive's preview, else the existing one.
   Residue comes first because it alone refuses the executed proof; the renewal comes before the
   archive because the archive verb needs a live Lease too. The renewal and archive commands are
   spelled once, in `src/ethos/adapters/mutation/remediation/guidance.py`, which `ethos status`'s
   renewal hint now reads too. An executed proof keeps its own next action.
7. **The setgid case reads its mode back.** The case `(True, 0o2755, False)` of
   `test_an_original_verifies_by_its_write_and_execute_bits` reads the file's mode after `chmod` and
   skips with the reason "the platform dropped the setgid bit" when the bit is not set. Every other
   case runs as before.

## Risks / Trade-offs

- [A note is easier to miss than a gap.] A session that reads only the gaps of a preview does not
  see the residue. → The preview's next action names its removal, and the executed proof refuses it
  in seconds.
- [The horizon is a lower bound.] A proof whose gates chain past the horizon can still lose its
  Lease. → The note names the horizon it used, so a reader can renew earlier.
- [A preview hours before the execution.] The Lease may have moved toward its end. → The executed
  proof reads the same note again at its start.
- [About a second at the start of a full proof that plans a residue gate.] The report reads Git's
  listing of the root; the Lease and the archive cost no reading of their own.

## Open Questions

- Should the Lease note become a refusal of an executed full proof? Inside DR-0029's freeze this is
  the owner's decision; a refusal would arrive with its own Change and a decision record.
