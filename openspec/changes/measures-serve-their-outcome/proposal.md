# Proposal

## Why

A countable threshold derived from a qualitative obligation can drift into being the goal
itself: a Change edits or deletes the protected result to make the count pass, and
acceptance and review check the count rather than the result. A read-only survey on
2026-12-24 of the 20 repositories bound to ETHOS on this host (each carrying
`.ethos/profile.toml`) found four repositories, in two domains, where this happened:

- `filmkit` made caption-and-label word overlap a refusal gate
  (`2026-11-04-gate-picture-continuity`); the cuts and reshaping of 30 picture names made to
  pass it are recorded and restored in `ethos-film`'s
  `2026-12-17-ethos-film-december-edition` decision 9, and another `ethos-film` Change dimmed
  a card below the seat count (`2026-11-13-tell-ethos-from-its-essence`). The owner withdrew
  the gate on 2026-11-29.
- `ddwg-film` made "at most four names and one accent colour per frame" a per-frame count
  acceptance; the picture lost phrases and names to reach zero.
- `architecture-publisher` amended "cards as large as their text" and "no stretched cards"
  so the blank-space gate would pass more plates (`2026-11-27-fill-the-tiers-figure`); the
  owner withdrew the fill on 2026-11-30 and restored the plain card on 2026-12-01.

The shared governance sources that every governed repository reads — the Product Design
Contract, `rules/README.md`, `rules/agents.md`, `system/README.md`, `docs/governance/docs-registry.md`,
`docs/governance/writing-standard.md`, the adoption and recovery contracts, `rules/release.md`,
`docs/reference/command-plane.md`, and the projected repository-work Skill — contain adjacent
limits (no substitution of development metrics, no silent relaxation to make a result pass)
but not this rule; the shared OpenSpec authoring rules in `paradigm.toml` carry none of it
either. The defect is therefore common to the shared method and authoring layer, not one
repository's standard.

## What Changes

- The Product Design Contract adds the rule that a derived countable threshold or gate is
  evidence for a protected outcome, never the goal, with the definitions, the required
  design statement, the direct observation acceptance and review must check, the conflict
  boundary, and the failure rule for damaging the protected content.
- `rules/agents.md` adds the agent duty referencing that section.
- The projected `ethos-repository-work` Skill routes intent alignment and verification to it.
- The shared OpenSpec design rule in `paradigm.toml` states the design duty, so every
  governed repository's `openspec/config.yaml` begins with it; ETHOS's own configuration
  keeps that shared prefix and no duplicate local rule.

No gate, schema or registry is added: the agent rules state that interpretation adequacy
cannot be certified by a structural gate and the contract says the compiler cannot certify
natural-language understanding. Business thresholds stay owned by each repository.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: adds the requirement that derived measures serve their
  protected outcomes in design, acceptance and review.

## Impact

`docs/governance/product-design-contract.md`, `rules/agents.md`,
`src/ethos/resources/skills/ethos-repository-work/SKILL.md`,
`src/ethos/contracts/paradigm/paradigm.toml`, `openspec/config.yaml`, and the
`repository-governance` capability specification. Governed repositories receive the shared
sources and common OpenSpec rules through the installed product; no adopter file changes
here.
