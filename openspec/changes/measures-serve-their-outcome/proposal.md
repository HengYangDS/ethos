# Proposal

## Why

A countable threshold derived from a qualitative obligation can drift into being the goal
itself: a Change edits or deletes the protected result to make the count pass, and
acceptance and review check the count rather than the result. A read-only survey of the
20 locally governed repositories on 2026-12-24 found four repositories, in two domains,
where this happened:

- `filmkit` made caption-and-label word overlap a refusal gate (`2026-11-04-gate-picture-continuity`);
  the cuts and reshaping of 30 picture names made to pass it are recorded and restored in
  `ethos-film`'s `2026-12-17-ethos-film-december-edition` decision 9, and another `ethos-film`
  Change dimmed a card below the seat count (`2026-11-13-tell-ethos-from-its-essence`). The
  owner withdrew the gate on 2026-11-29.
- `ddwg-film` made "at most four names and one accent colour per frame" a per-frame count
  acceptance; the picture lost phrases and names to reach zero.
- `architecture-publisher` amended "cards as large as their text" and "no stretched cards"
  so the blank-space gate would pass more plates (`2026-11-27-fill-the-tiers-figure`); the
  owner withdrew the fill on 2026-11-30 and restored the plain card on 2026-12-01.

The shared governance sources that every governed repository reads — the Product Design
Contract, `rules/agents.md`, `rules/evidence.md`, the projected repository-work Skill and
the OpenSpec configuration guidance — state none of this distinction. The defect is
therefore common to the shared method and evidence layer, not one repository's standard.

## What Changes

- The Product Design Contract adds the rule that a derived measure is evidence for a
  protected outcome, never the goal, with the required design statement, the direct
  observation acceptance and review must check, and the conflict rule.
- `rules/agents.md` adds the agent duty for adopting, designing, accepting and reviewing a
  threshold.
- `rules/evidence.md` states that a passing threshold supports a verdict only together with
  the direct observation of its protected outcome.
- The projected `ethos-repository-work` Skill adds the method row guidance for intent
  alignment and verification.
- ETHOS's own `openspec/config.yaml` requires a design to state the protected outcome, its
  divergence from a threshold, and the direct evidence.

No gate, schema or registry is added: the contract states that interpretation adequacy
cannot be certified by a structural gate. Business thresholds stay owned by each
repository.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: adds the requirement that derived measures serve their
  protected outcomes in design, acceptance and review.

## Impact

`docs/governance/product-design-contract.md`, `rules/agents.md`, `rules/evidence.md`,
`src/ethos/resources/skills/ethos-repository-work/SKILL.md`, `openspec/config.yaml`, and
the `repository-governance` capability specification. Governed repositories receive the
shared sources through the installed product projection; no adopter file changes here.
