# Proposal

## Why

The documentation registry already owns the rule this change applies: a document that is not the
owner of a meaning "links its owner instead of restating it" (`docs/governance/docs-registry.md`,
"Semantic Authority And Carrier Boundaries"). A measured pass over the docs root on 2026-12-10
covered 98 pages and 2,302 prose paragraphs and found 83 paragraphs on 21 pages that carry a
backticked path, file or dotted key owned by source, a schema, the gate registry or a configuration
file. Some of them copy a closed list or a default value from that owner: when the owner changes,
the page is wrong and no gate reports it.

## What Changes

- Read every hit paragraph against the test in `design.md` decision 1, and repair each bare copy of
  a closed list or a default value by naming its owner. Twenty-one such passages were found on
  thirteen pages: ten in the first pass, and eleven more found by the independent review of task
  3.2. The other hits explain, navigate, or explain a vocabulary value by value, which decision 1
  leaves to generation.
- Defer two pages: `docs/governance/product-design-contract.md` (2 hits) is changed by the lane
  `work/20261209-kernel-scope` and rewritten again by the planned contract delta;
  `docs/history/docs-topology-contract-20260708.md` (1 hit) is a dated record, and its literal
  stays.
- Align no existing table: the owner's decision of 2026-11-28 gives table alignment to a repair
  command after a reported release, with no hand edit before.
- No page or directory is renamed, no front matter or page state changes, and no gate is added.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `.openspec.yaml` sets `skip_specs: true`: the carrier-boundary rule is already accepted, and
this change applies it to prose without changing observable behavior.

## Impact

Thirteen pages under `docs/`, listed with each repaired passage in `design.md` decision 3. No
code, schema, configuration or runtime behavior changes. The four docs gates (`docs-registry`,
`markdown-links`, `markdown-lint`, `prose`) must pass on the changed tree from the lane's source; a
broken owner link fails `markdown-links`.
