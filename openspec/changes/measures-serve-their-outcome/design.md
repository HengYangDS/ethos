# Design: measures serve their outcome

## Context

See `proposal.md` - Why. The shared sources that the installed product projects to every
governed repository are `docs/governance/product-design-contract.md` (product meaning),
`rules/README.md`, `rules/agents.md` (agent behaviour), `docs/governance/docs-registry.md`,
`docs/governance/writing-standard.md`, the adoption and recovery contracts,
`rules/release.md`, and `docs/reference/command-plane.md`. Adopters' own OpenSpec
configurations and business standards stay local to them.

Constraints from the current contract: interpretation adequacy cannot be certified by a
structural gate; each fact has one semantic owner and other carriers state duties and
reference it; the contract stays within the document length bound.

## Goals / Non-Goals

**Goals:** state the protected-outcome rule once in its owner and carry the matching duties
on the shared surfaces agents and reviewers read; make the rule visible in ETHOS's own
Change authoring guidance without inventing machinery.

**Non-Goals:** no new gate, schema, report, registry, or Skill; no change to any adopter's
business threshold, film standard, or figure standard; no repair of the witness Changes
in other repositories in this Change.

## Decisions

### Decision 1: One owner for the rule, duties on the existing surfaces

The Product Design Contract owns the invariant: it is the product meaning that feedback can
correct the understanding of purpose, and the binding rule is that a derived measure is
evidence for its protected outcome, never the goal. `rules/agents.md` carries the agent's
action when designing, accepting or reviewing a Change that uses a countable threshold.
`rules/evidence.md` carries the verdict duty: a passing threshold supports a passing verdict
only with the direct observation of its protected outcome. The projected
`ethos-repository-work` Skill carries the method route. ETHOS's `openspec/config.yaml`
carries the design rule for ETHOS's own Changes. Each carrier states its own duty and does
not redefine the invariant.

Rests on: docs-registry "Semantic Authority And Carrier Boundaries"; Product Design
Contract "Recursive Domain Feedback" and "OpenSpec Acceptance And Closeout".

### Decision 2: What the rule says

A derived countable threshold or gate is evidence for a protected outcome, never the goal
itself. A Change that adopts one names the protected outcome it approximates, how the two
can diverge, and the direct observation that shows the outcome survives. Acceptance and
review check that observation as well as the threshold; when they conflict, the protected
outcome prevails. Removing, shortening or reshaping the protected result to meet the count
fails the obligation instead of satisfying it.

Considered: naming only "do not game metrics" without the required statement — refused,
because a later reviewer cannot see whether the outcome was ever identified. Chosen
because the cases in the four surveyed repositories each show a threshold whose divergence
from the outcome was invisible to the acceptance check.

### Decision 3: No mechanical gate and no new Skill

A structural gate could only look for a heading or keyword and would falsely pass a
mechanically filled design; the contract already states that the adequacy of an
interpretation cannot be certified by a structural gate. A new Skill is unnecessary because
the existing rules surface carries duties and the projected repository-work Skill already
routes intent alignment and verification. Per-repository edits are out of scope and
unnecessary: the shared sources already reach every governed repository through the
installed product projection.

## Risks / Trade-offs

- [The rule is not machine-enforced] → the rule names its own direct observation as the
  falsifier; acceptance and independent review remain the judgment boundary, as with the
  other agent-method rules.
- [Installed copies and adopters do not see the rule until the product is released and
  installed] → the Change claims source-level guidance only; the report names this as
  unverified until installation.
- [ETHOS's own `openspec/config.yaml` change does not change other adopters' configs] →
  their agents still read the shared sources through `governance_context`; authoring
  configs stay locally owned as the docs registry requires.

## Migration Plan

None. Reverting the commit restores the prior text; no state or projection migrates.
