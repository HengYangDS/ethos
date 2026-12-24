# Proposal

## Why

A refusal names its gap codes, and the registry of codes can state the repair of each, but only a
few commands print it. Three repositories stopped at refusals that were right and said nothing of
what to do: where a product declares its own command, how a merge continues with several active
Changes, and how a patch is admitted while the index holds a conflict. Each came back to ETHOS as
a defect report.

## What Changes

- Every command's result carries the registered repair of each gap that it lists, once for each
  code: as a note in `diagnostics` of the JSON result and as a `repair:` line in the human output.
  The MCP server returns the same notes.
- A repair that the next action already states in the same words is not repeated.
- The registry states the repair of `product_reference_not_admitted_at_baseline`,
  `openspec_active_change_ambiguous` and `prewrite_index_prestate_unavailable`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `command-plane`: a result names the registered repair of each gap that it lists.

## Impact

`src/ethos/application/result_projection.py`, `src/ethos/surface/cli/output.py`,
`src/ethos/surface/mcp/server.py`, `src/ethos/contracts/codes/gaps.toml`, their tests, the
`command-plane` delta and `CHANGELOG.md`. No verdict, gap, exit status or result field changes; the
result schema stays at version 3.
