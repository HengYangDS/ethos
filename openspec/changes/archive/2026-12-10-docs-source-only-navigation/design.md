## Context

See proposal.md - Why. Two facts decide the repair:

- Every page under `docs/` ships inside the wheel as a package resource
  (`pyproject.toml` `force-include`), and
  `tests/unit/repository/test_context.py::test_installed_navigation_preserves_required_links_without_source_checkout`
  resolves every non-fragment link against that resource closure. A link outside
  it must carry the title `source-only`, and its text must say `source`.
- Sixteen links already use that device for `openspec/`, `plans/`, `decisions/`
  and `README.md`; none yet points at `src/`.

## Goals / Non-Goals

- Goal: the shipped page keeps naming the declaration that owns each value, and
  the installed-navigation contract holds.
- Non-goal: changing what the page says, or where any value is declared.

## Decisions

- **Label the links, do not drop them.** The four targets are the owners the
  repair named; replacing them with prose paths would lose the edge for a source
  reader. Code targets read `` `file.py` (source)``; spec targets read
  `ETHOS source <name>`, matching the sixteen existing labels.
- **Alternative rejected: point at a shipped page instead.** No shipped page
  states the host declaration defaults, the result-envelope derivation, or the
  budgets; a link there would be a weaker owner.

## Risks / Trade-offs

- [A future link to `src/` repeats the defect] → the test fails on the next
  proof; the label is the fix, and `docs/governance/docs-registry.md` already
  owns the carrier rule.
