# Design: measures serve their outcome

## Context

See `proposal.md` - Why. The shared sources that the installed product projects to every
governed repository are `docs/governance/product-design-contract.md` (product meaning),
`rules/README.md`, `rules/agents.md` (agent behaviour), `system/README.md`,
`docs/governance/docs-registry.md`, `docs/governance/writing-standard.md`, the adoption and
recovery contracts, `rules/release.md`, and `docs/reference/command-plane.md`. Every governed
repository's `openspec/config.yaml` also begins with the common artifact rules declared in
`src/ethos/contracts/paradigm/paradigm.toml` under `[openspec.rules]`. Adopters' own OpenSpec
configurations after that prefix and business standards stay local to them.

Constraints from the current contract and rules: the compiler cannot certify natural-language
understanding, and the agent rules state that interpretation adequacy cannot be certified by a
structural gate; each fact has one semantic owner and other carriers state duties and
reference it; the contract stays within the document length bound.

## Goals / Non-Goals

**Goals:** state the protected-outcome rule once in its owner and carry the matching duties
on the shared surfaces agents, reviewers, and Change authors read; make the rule part of the
shared OpenSpec authoring rules without inventing machinery.

**Non-Goals:** no new gate, schema, report, registry, or Skill; no change to any adopter's
business threshold, film standard, or figure standard; no repair of the witness Changes
in other repositories in this Change.

## Decisions

### Decision 1: One owner for the rule, duties on the existing surfaces

The Product Design Contract owns the invariant and its definitions. `rules/agents.md` states
only the agent's action and links the contract section. The projected `ethos-repository-work`
Skill routes intent alignment and verification to the `product-meaning` rule.
`paradigm.toml` `[openspec.rules].design` states the design-stage duty every governed repository
inherits in the common prefix of its `openspec/config.yaml`; ETHOS's own configuration keeps
that shared prefix. `rules/evidence.md` is not changed: it is not in the projected reader
sources, and the contract section already states the verdict and failure rule.

Rests on: docs-registry "Semantic Authority And Carrier Boundaries"; Product Design
Contract "Recursive Domain Feedback" and "Feedback Intent Preservation"; rules/README
placement and upstream enforcement.

### Decision 2: What the rule says

The contract section defines a protected outcome (the qualitative result an obligation
exists to protect), a derived measure (a count computed from artifacts to approximate it),
and a direct observation (evidence of the outcome judged by its consumer's own standard).
When a qualitative accepted obligation is carried by a derived measure, the Change design
names the protected outcome, how the measure can diverge from it, and the direct
observation; acceptance and review check both. A passing measure whose observation shows
the outcome degraded fails; it does not override a required gate or exact proof. An
authorized revision of the obligation is a new intent, not a conflict. Removing, shortening,
or reshaping the content or behavior carrying the outcome to meet the count fails.

Considered: naming only "do not game metrics" without the required statement — refused,
because a later reviewer cannot see whether the outcome was ever identified. Chosen
because the cases in the four surveyed repositories each show a threshold whose divergence
from the outcome was invisible to the acceptance check.

### Decision 3: No mechanical gate and no new Skill

A structural gate could only look for a heading or keyword and would falsely pass a
mechanically filled design; the agent rules already state that interpretation adequacy
cannot be certified by a structural gate. A new Skill is unnecessary because the existing
rules surface carries duties and the projected repository-work Skill already routes intent
alignment and verification. Per-repository edits are out of scope: the shared sources and
the common OpenSpec rules reach every governed repository through the installed product.

## Risks / Trade-offs

- [The rule is not machine-enforced] → the rule requires each Change to name its own direct
  observation; acceptance and independent review remain the judgment boundary, as with the
  other agent-method rules.
- [Installed copies and adopters do not see the rule until the product is released and
  installed] → this Change claims source-level guidance only; delivery and installation
  remain separate claims.
- [An adopter's OpenSpec configuration is not rewritten here] → the shared common rule
  enters through the paradigm declaration and is checked by the existing paradigm gap; the
  adopter's own rules after the prefix stay local.

## Migration Plan

None. Reverting the commit restores the prior text; no state or projection migrates.
