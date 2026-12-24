# Tasks

## 1. Shared rule

- [x] 1.1 Add the protected-outcome section and invariant 16 to
      `docs/governance/product-design-contract.md`. Done when the contract defines protected
      outcome, derived measure, and direct observation; states the design statement, the
      acceptance and review check, the conflict boundary, and the failure rule; and the
      docs-registry provider report over the repository root returns `verdict: pass` with no
      required gaps.
- [x] 1.2 Add the agent duty to `rules/agents.md`. Done when the Rules section links the
      contract section for a qualitative obligation carried by a derived countable threshold
      or gate, names the protected outcome, divergence, and direct observation, and forbids
      removing, shortening, or reshaping the content carrying the outcome to pass the count.
- [x] 1.3 Add the shared design rule to `src/ethos/contracts/paradigm/paradigm.toml` under
      `[openspec.rules].design`. Done when every governed repository's common design rules
      require a Change design to apply the contract section.
- [x] 1.4 Add the method route to `src/ethos/resources/skills/ethos-repository-work/SKILL.md`.
      Done when the intent-alignment and verification rows route to the contract rule where a
      qualitative requirement is carried by a derived threshold.
- [x] 1.5 Align ETHOS's `openspec/config.yaml` design rules with the common rules. Done when
      its design rules begin with the paradigm's common rules and carry no duplicate local
      rule.

## 2. Acceptance

- [x] 2.1 Validate the Change and the affected checks. Done when
      `openspec validate measures-serve-their-outcome --strict` passes, the paradigm's
      openspec-rules check reports no gap against ETHOS's configuration, the changed
      Markdown passes the repository format check, and the targeted tests pass.
- [ ] 2.2 Obtain an independent review of the lane diff against the base. Done when a
      reviewer that did not author the change covers every changed path and each finding has
      a verdict.
