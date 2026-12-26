# Design

## Context

See the proposal. ETHOS states a repair for a gap in two places: the gap registry row's `repair`
field (`src/ethos/contracts/codes/gaps.toml`), which `with_repairs` projects into result
diagnostics and `repair_for` reads; and the remediation table
(`src/ethos/adapters/mutation/remediation/guidance.py`), which `land` and accepted admission carry
in `data.remediation` and `gap_remedy` reads. A proof refused at the plan reads neither:
`plan_next_action` returns one generic sentence except for the focused-axis case.

The quality gaps are computed before any gate runs by `quality_verifier_gaps`, which reports
`quality_obligation_unproven:<axis>` both for an axis the profile maps to no gate and for a mapped
gate that lacks a verifier for the axis. An executed refusal adds `data.quality_obligation_detail`
only when a mapped gate's evidence left subjects unclaimed; a preview carries no detail.

## Goals / Non-Goals

**Goals:**

- A reader of a proof refusal learns the cause and the repair from the result itself.
- An axis with no gate mapped and an axis whose evidence left subjects unclaimed are different
  gaps with different repairs.
- The `[proof]` declaration that a repository writes is stated in the configuration reference.

**Non-Goals:**

- A repair for every registered code.
- Changing which gates run, any verdict or any exit status.
- Merging the two repair tables.
- A way to hold Python code without a quality floor.

## Decisions

- **The plan's next action consults the existing repair owners in order.** `plan_next_action` keeps
  the focused-axis next action, then takes `gap_remedy(gaps)` (the remediation table), then
  `repair_for(gaps[0])` (the registry), then the generic sentence. Alternative: add a remediation
  hint for every plan gap, which repeats the registry row.
- **A gapped proof result carries `data.remediation`.** It holds `remediation_for_gaps` of the
  required gaps, the shape `land` already returns, on plan refusals, resolution refusals and the
  executed refusal `refuse_quality_obligation` raises. Alternative: rely on the registry's repair
  notes alone; rejected because the remediation table has no registry row.
- **A new gap code for an axis the profile maps to no gate.** `quality_verifier_gaps` reports
  `quality_gate_undeclared:<axis>` when the code correctness map names no gate for the axis; a
  mapped gate without a verifier keeps `quality_gate_verifier_missing:<axis>:<gate>`; a mapped
  gate whose evidence left subjects unclaimed, and a focused selection that left the axis out,
  keep `quality_obligation_unproven:<axis>`. Alternative: keep the name and add a reason to the
  detail; rejected because a reader and the focused-axis next action key on the gap name, and the
  two causes need different repairs.
- **The registry states the repairs of the proof-policy family.** Each row names the file and key
  that owns the declaration, or the command that retries: `quality_gate_undeclared`,
  `quality_gate_verifier_missing`, `proof_floor_empty`, `gate_provider_unresolved`,
  `gate_policy_source_missing`, `gate_policy_source_invalid`, `gate_registry_invalid`,
  `expected_head_mismatch`, `full_proof_requires_execute`. Alternative: a remediation hint for
  each; rejected because the registry already reaches every result that carries the code.
- **The configuration reference states the declaration.** The profile section of
  `docs/reference/configuration.md` names `code_correctness_gates`, `code_correctness_map`, the
  gate fields that a quality gate needs and the two quality providers.

## Risks / Trade-offs

- [A caller keys on `quality_obligation_unproven:<axis>` for an undeclared axis] → the new code is
  registered, its repair names the declaration, and the focused-axis next action is unchanged.
- [A repair names a provider that is renamed later] → the repairs name provider ids the gate
  provider registry owns, and a rename changes both in one search.
