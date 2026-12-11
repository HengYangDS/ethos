# Proposal

## Why

A proof that fails tells the reader which codes it kept, and too little of the failure. Three
measurements shape this Change.

- On 2026-12-11 a governed repository's session proved head `76f70129e` through the global
  console. The console re-executes in the runtime selected for the lane, built from `c4c5d3e61`,
  and every gate refused with `gate_provider_source_mismatch` before any ran. The refusal named a
  module path and a next action; neither the head it required nor the build that answered, and not
  the interpreter to use, appeared in the result.
- The entry `blocked-proof-hides-reported-gaps` (open since 0.2.0-beta.11) measured the second
  case again on 2026-12-11 under 0.2.0-beta.14: a blocked proof kept
  `gate_failed:local-install-smoke`, `gate_dependency_not_proven:local-install-smoke` and
  `gate_execution_not_proven:release-sbom`. The gate's own reason,
  `hook_runtime_interpreter_source_unavailable` with the interpreter it refused, sat only in that
  check's `stderr` inside the artifact. The result named none of it, and its one next action was
  `ethos plan --changed --json`, which reported no gap on that head.
- Read on 2026-12-12 at `candidate/dev`: `contracts/outcome.py` projects each non-pass check as
  `gate_failed:<gate>`, its diagnostics' gaps and three small facts, and drops the diagnostic's own
  `error` and `stderr`; `summarize_checks` drops both streams from `data.checks` as well. So a
  reader who wants the gate's sentence must open the proof artifact and find the check.

The rule that a candidate-bound check refuses a different implementation stays. What is missing is
the naming: which two commits disagreed, which interpreter ran, and what the earliest failed gate
said.

## What Changes

- A failed check's cause record carries the gate's own message: the leading diagnostic's `error`
  when it has one, else the first non-empty line of its captured `stderr`, capped and marked when
  cut. A provider's JSON stdout is never used as a message.
- Dependency-blocked checks follow every executed failure in the result's cause order, so the
  earliest failure that carries a message leads `required_gaps` and `diagnostics`.
- Both execution-source refusals name the head the plan requires, the commit that answered, and
  the interpreter path in use, and their next action names the admitted checkout's interpreter
  rather than a console that re-executes in a selected runtime.
- The remediation table gains rows for `gate_provider_source_mismatch:<gate>:<reference>` and
  `gate_execution_not_proven:<gate>`, naming where the message and the interpreter are read.
- Regressions for the three cases: a source-mismatch refusal naming both commits and the
  interpreter; a dependency chain whose blocked gate is declared first leading with the root
  failure's message; and a root `.pytest_cache` reported as
  `generated_artifact_root_cache_drift:.pytest_cache`.
- The defect entry `blocked-proof-hides-reported-gaps` moves to `state: "closed"`; the release
  that ships this repair deletes it.

Not breaking: no gap code is added, renamed or removed; every existing reader of
`gate_execution_not_proven:<gate>` and `gate_failed:<gate>` keeps its value.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `command-plane`: a result that keeps a failed part keeps that part's own message, and a source
  refusal names the two commits and the interpreter, so a reader recovers without the artifact.

## Impact

`contracts/outcome.py`, the two execution-source refusals in `adapters/gates/verification.py` and
`adapters/mutation/proof.py`, one remediation table, the defect entry, and their tests. No
command, gate or shipped-file reader changes its verdict.

Out of scope: whether the console should stop re-executing in a selected runtime (the entry
`console-reexecutes-in-selected-runtime` stays open), and how a repository declares its coverage
sources.
