# Tasks

## 1. The message and the two refusals

- [x] 1.1 Derive a failed check's message in `gate_outcome` from its leading diagnostic's `error`, else its first non-empty `stderr` line, capped and marked, and see the new case in `tests/unit/kernel/test_outcome.py` pass.
- [x] 1.2 Keep a composed failed check's message in its result diagnostic, and see the composed-result case in `tests/unit/kernel/test_proof_causes.py` pass with the message read.
- [x] 1.3 Name the required commit, the answering commit and the interpreter in `assert_provider_execution_source` and its next action, and see `test_public_execution_rejects_foreign_provider_before_any_gate` assert all three.
- [x] 1.4 Give the plan-level `assert_proof_execution_source` the same naming fragment in its pre-gate refusal, and see its own test read the observation.
- [x] 1.5 Map `gate_provider_source_mismatch:<gate>:<reference>` and `gate_execution_not_proven:<gate>` to their repair text in `remediation/guidance.py`, and see the remediation tests pass.
- [x] 1.6 Pin a root `.pytest_cache` as `generated_artifact_root_cache_drift:.pytest_cache` and see the audit case fail on the bare verdict and pass with the named path.
- [x] 1.7 Move `defects/blocked-proof-hides-reported-gaps.md` to `state: "closed"` and name this Change in it.

## 2. Validation

- [x] 2.1 Run `ruff check --ignore-noqa` and `ruff format --check` under `.config/checks/ruff/ruff.toml` on every changed file, and see both pass.
- [x] 2.2 Run `openspec validate proof-failure-report --strict` and see it pass.
- [x] 2.3 Split the quality-tool stream custody cases out of `tests/unit/adapters/gates/test_runner_failure_boundaries.py` into `test_runner_stream_custody.py`, so each file stays within the 500-effective-line ceiling, and see both files' tests pass.

## Workflow follow-up

- [x] Have the whole change read by a reviewer that has not seen it, and answer each finding in code or
  in this design.
- Prove the archived head with a full proof before landing.
