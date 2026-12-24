# Evidence Rules

Purpose: define what can support a bounded repository verdict.

| Field     | Rule                                                                                                    |
| --------- | ------------------------------------------------------------------------------------------------------- |
| Authority | `ethos prove --json`, `ethos status --json`, docs registry, OpenSpec records, Git facts                 |
| Trigger   | Evaluating readiness, assurance, proof, completion, landability, or publishability.                     |
| Action    | Bind the verdict to current command output or an Attestation, exact HEAD, scope, and evidence location. |
| Evidence  | Passing command JSON or an Attestation selected by `refs/ethos/attestations-set`.                       |
| Stop      | Verdict lacks HEAD binding, command, scope, or verifier output.                                         |

## Rules

- Do not claim completion from unit tests alone when the touched path requires
  docs, schema, projection, security, release, or profile-scoped assurance.
- Command JSON is machine evidence; Markdown explains human judgment.
- Generated runtime logs and JSONL streams are not truth until summarized into
  a bounded Attestation.
- Local fallback evidence must be gathered on a stable Git HEAD; if HEAD moves
  during a gate bundle, discard the evidence and rerun on the new head.
- Evidence must distinguish dry-run readiness from executed proof.
- A passing derived countable threshold or gate supports a passing verdict only with the
  direct observation of its protected outcome, as [Derived Measures And Protected
  Outcomes](../docs/governance/product-design-contract.md#derived-measures-and-protected-outcomes)
  defines; a threshold reached by removing, shortening, or reshaping the protected result
  supports none.
