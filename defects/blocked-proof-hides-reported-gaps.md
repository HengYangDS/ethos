---
title: "A blocked proof result hides reported gaps and names one repair for many gaps"
state: "closed"
since: "v0.2.0-beta.11"
workaround: "Read the paradigm report itself; `ethos lane repair-paradigm --json` previews it."
---

Found 2026-11-22 from a governed repository's preview of `ethos prove --full` under
0.2.0-beta.11: verdict `block`, 67 required gaps of two kinds (66
`repository_paradigm_authored_name`, 1 `repository_paradigm_configuration_carrier`).

- The result's `data` is empty. The paradigm report's `reported_gaps` and `name_admissions` are
  not in it, so a reader cannot tell from the result whether an obligation that stopped blocking
  in this release is still reported.
- The result's one `next_action` is the repair of the configuration carrier. Sixty-six of the 67
  gaps are of another kind, and their repair is not named.
- The authored-name repair text names a rename or a `linguist-vendored` or `linguist-generated`
  mark. It does not name the profile's `identifier_sources`, which the same release ships for a
  name that an upstream data contract fixes.

The workaround's command is named from the source (`adapters/mutation/paradigm_repair.py` reads
the same report); it was not run on that repository.

Measured again 2026-12-11 under 0.2.0-beta.14, on a different gap family and at the gate level:

- `ethos prove --execute --full` on a behaviour gap returned `block` with 20 required gaps and
  `data.failing` empty; `bound.full_bytes` was 621697, so the whole result sat in a side payload
  and the printed data held only `required_gaps`, `artifact_reference`,
  `proof_attestation_selected` and `footprint`. What the refused quality axis had left unclaimed
  was reachable only inside the artifact.
- A later run reduced to `gate_failed:local-install-smoke`,
  `gate_dependency_not_proven:local-install-smoke` and
  `gate_execution_not_proven:release-sbom`. The gate's own reason,
  `hook_runtime_interpreter_source_unavailable` with the interpreter it refused, appeared only in
  that check's `stderr` inside the artifact. The result named none of it, and its one next action
  was `ethos plan --changed --json`, which reports no gaps on that head.

Repaired by the Change `proof-failure-report` (2026-12-12, on `dev`): a gapped proof result keeps
each failed check's own message — its leading diagnostic's `error`, else the first non-empty
`stderr` line, bounded and marked — so the refused interpreter's reason is readable in the result;
a source refusal names the required commit, the answering commit and the interpreter; and the
remediation table names the repairs of `gate_provider_source_mismatch:` and
`gate_execution_not_proven:`, so the result's one next action no longer falls back to
`ethos plan --changed --json`.
