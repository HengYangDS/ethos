# Design

## Context

See proposal.md - Why. The carriers this Change touches, read on 2026-12-12 at `candidate/dev`:

- `contracts/outcome.py` holds `Outcome.part`, which builds one bounded record per non-pass part,
  and `gate_outcome`, which projects each non-pass check as `gate_failed:<gate>` (or
  `gate_unknown:<gate>`), the check's diagnostics' `required_gaps`, and the facts named in
  `_CAUSE_FACTS` and `_CHECK_FACTS`. The record reaches `EthosResult.diagnostics` through
  `assess_proof_execution`; `required_gaps[0]` reaches the printed step as its `why`.
- `application/proof/report.py`'s `summarize_checks` deliberately drops both streams from
  `data.checks`; the proof artifact keeps them whole.
- `adapters/gates/verification.py`'s `assert_provider_execution_source` compares the plan head with
  `invoking_build_identity().source_commit` and refuses with
  `gate_provider_source_mismatch:<gate>:<reference>` before any gate.
- `adapters/mutation/proof.py`'s `assert_proof_execution_source` refuses
  `proof_execution_source_changed` when the checkout moved under the plan; without checks it raises
  a refusal that carries no observation.
- `adapters/mutation/remediation/guidance.py` is the one table from a gap to its repair text.
- `contracts/plan.py`'s `TransitionPlan.closure` orders nodes by `dependency_order`, so a plan's
  nodes, and therefore a proof's checks, already place a prerequisite before its dependents. The
  earliest failure is the first non-pass check; no reordering is needed.

Tool survey, 2026-12-12: the deployed skills and CLIs matched none of this. `evidence-auditor`
reviews whether claims are backed, `owner-intent` keeps the owner's words, `agent-handoff-packet`
packages work for another agent, and the CLI hub's catalog holds no proof-result surface. The work
belongs in the carriers above.

## Goals / Non-Goals

**Goals:**

- One derivation of a failed check's message, kept in the result's record, which the result prints
  in its diagnostics.
- One fragment naming a source refusal's two commits and its interpreter, used by both refusals.

**Non-Goals:**

- Changing a gate's verdict, a gap's name or the artifact's contents.
- Deciding whether the console should re-execute in a selected runtime.

## Decisions

### The message is derived where the record is built

`gate_outcome` already visits every non-pass check and holds its diagnostics; a second derivation in
the runner would have to know a provider gate's and a command gate's shapes separately and could
disagree with the record. Alternative rejected: reading the streams in `summarize_checks`, which is
a projection that exists to drop payloads and whose output a reader compares whole.

Precedence: the leading diagnostic's `error` (one line, written by `failure_evidence`), else the
first non-empty line of that diagnostic's `stderr`, else the first non-empty line of the check's own
`stderr`. `stdout` is never read: a provider gate's stdout is one JSON document, whose first line is
the whole document rather than a sentence.

The message is capped at 240 characters, cut at a character boundary and marked with a trailing
ellipsis. The regression measures the record: a check whose stderr is 4 KiB yields a 241-character
message, and the uncapped stream stays in the proof artifact, where it already is.

### The two refusals share one naming fragment

`assert_provider_execution_source` already reads the head and the answering identity;
`assert_proof_execution_source` reads the head and can read the identity. One private helper returns
`required_source_commit` (the plan's head), `running_source_commit` (the identity that answered) and
`interpreter` (`sys.executable`); each refusal puts the fragment in its observation. The plan-level
refusal today raises `refusal(*gaps)` with no observation when no check ran; it becomes an
`OutcomeError` carrying the same fragment and the gap.

The next action names the interpreter that answered rather than a path the product cannot know:
`.venv/bin/python` is one repository's choice, and a runtime's own `python/bin/python` is the thing
that answered. The fragment carries the next action too, so both refusals say to run the proof with
an interpreter built from the required commit and name both commits. The gate refusal keeps
`runner_module_path` as its own key; the plan-level refusal has no module path to name.
Alternative rejected: repeating the console command, which re-executes in the selected runtime and
meets the same refusal.

### The ordering stays as it is

`TransitionPlan.closure` sorts nodes by `dependency_order`, so a prerequisite's check precedes every
dependent's and `gate_outcome` yields the root failure first. This is recorded so that a later reader
does not add a partition the plan already guarantees. No regression is added: this Change neither
sorts nor partitions, so the order it relies on is the plan's and is already covered where the plan
is.

## Risks / Trade-offs

- A message may repeat a path or a credential the gate printed. The artifact already holds the whole
  stream, and `gate-output-redaction` owns masking; this Change neither widens nor narrows what is
  kept, and its record is smaller than the artifact it summarizes. → Stated as out of scope in the
  proposal; no new exposure.
- A 240-character cap can cut a provider's sentence. → The artifact keeps the whole stream, and the
  record's marker says it was cut.
- Tests that compare a failed part's record whole must learn the new fact. → Updated where the
  record is asserted; named in tasks.

## Migration Plan

None: no gap code, store or format changes. A result written before this Change and read after it
keeps its shape.
