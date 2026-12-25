# Proposal

## Why

On 2026-12-25 a governed repository's full-proof preview refused with two gap names and one
generic sentence: `required_gaps` held `quality_obligation_unproven:behavior` and
`quality_obligation_unproven:static-analysis`, `next_action` read `repair the Commitment or
repository facts`, and `data` was empty. Nothing said that `.ethos/profile.toml` declared no
`[proof]` gate, or what to declare; the session read other repositories' profiles to learn the
shape.

The case belongs to a class measured on `dev` at `86f6eeae4`:

- The proof plan path returns one generic sentence for every plan gap except a focused-axis
  refusal. The registry's `repair` and the remediation table are not consulted there.
- Of the gap codes the proof and plan path can raise, two carry a registry `repair`; eleven have
  a remediation hint; the rest reach the reader with no repair at all.
- The one hint for `quality_obligation_unproven:<axis>` tells the reader to read
  `data.quality_obligation_detail.<axis>`, which a preview does not carry and an executed refusal
  omits when the axis maps to no gate — the case that happened.
- `quality_obligation_unproven:<axis>` names two causes that need different repairs: an axis the
  profile maps to no gate, and a mapped gate whose evidence did not claim every subject.
- No page under `docs/` states the `[proof]` declaration: `code_correctness_gates`,
  `code_correctness_map`, `[[proof.gates]]`, and the quality providers.

## What Changes

- A proof refused at the plan names the repair of its first gap when the remediation table or the
  registry states one, and carries `data.remediation` for every gap that has a hint, as `land`
  does.
- An axis of the code correctness map that the profile maps to no gate is refused as
  `quality_gate_undeclared:<axis>`, whose registered repair names the declaration in
  `.ethos/profile.toml`. `quality_obligation_unproven:<axis>` keeps to a mapped gate whose
  evidence left subjects unclaimed and to a focused selection that left the axis out.
- The registry states a repair for the proof-policy gaps a repository can act on:
  `quality_gate_undeclared`, `quality_gate_verifier_missing`, `proof_floor_empty`,
  `gate_provider_unresolved`, `gate_policy_source_missing`, `gate_policy_source_invalid`,
  `gate_registry_invalid`, `expected_head_mismatch` and `full_proof_requires_execute`.
- The remediation hint for `quality_obligation_unproven:<axis>` names the executed proof's detail
  and the case that has none.
- The configuration reference states the `[proof]` declaration and the two quality providers.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `command-plane`: a proof refusal carries the repair of its gaps, and an axis the profile maps to
  no gate has its own gap.
- `quality`: an axis the code correctness map names no gate for is refused as
  `quality_gate_undeclared:<axis>`; every other refusal of an axis keeps
  `quality_obligation_unproven:<axis>`.

## Impact

`src/ethos/application/proof/`, `src/ethos/repository/policy/quality/obligations.py`,
`src/ethos/adapters/mutation/remediation/guidance.py`,
`src/ethos/adapters/mutation/proof_validation.py`, `src/ethos/contracts/codes/gaps.toml`,
`docs/reference/configuration.md`, their tests and `CHANGELOG.md`. A gap name changes for an axis
the profile maps to no gate; verdicts, exit statuses and the focused-axis next action stay.
