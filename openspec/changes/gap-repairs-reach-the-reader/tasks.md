# Tasks

## 1. The repair reaches the proof refusal

- [ ] 1.1 Make `plan_next_action` take the remediation hint, then the registered repair, then the
      generic sentence. Done when a full-proof preview whose first gap has a registered repair
      names that repair, and the focused-axis next action is unchanged.
- [ ] 1.2 Carry `data.remediation` on a gapped proof result. Done when a refused proof lists one
      hint per gap that the remediation table names.

## 2. The quality gap names its cause

- [ ] 2.1 Refuse an axis the profile maps to no gate as `quality_gate_undeclared:<axis>`.
      Done when a profile with code subjects and no gate mapping reports that code for both axes,
      and a mapped gate without a verifier keeps `quality_gate_verifier_missing`.
- [ ] 2.2 State the repairs of the proof-policy family in the registry and correct the
      `quality_obligation_unproven` hint. Done when each new repair names the declaration or the
      command that clears the gap.

## 3. The declaration is stated

- [ ] 3.1 State the `[proof]` declaration and the quality providers in the configuration
      reference. Done when the reference names every key that a quality gate needs.

## 4. Record

- [ ] 4.1 Record the Change under `[Unreleased]` in `CHANGELOG.md`.

## Workflow follow-up

- Review, archive, prove, publish, land and retire with the lane that carries this Change.
