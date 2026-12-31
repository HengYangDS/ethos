# Proposal

## Why

The shipped adopter CI model pins `jdx/mise-action` at commit c722c743… (v5.7.0). The latest
stable release is v5.8.0 (commit 52c224d3fd1306f28093070a2459b5ad26d3fcf7, published
2026-12-28T20:30:48Z, past the 24-hour release-age bound). DDWG raised the gap as request 23
(relayed by 纳管回流 on 2026-12-31): adopters' generated `.github/workflows/ci.yml` carry the
model's pin, and the owner's standing instruction is that supply moves to the latest stable
release. The owner asked for this move first on 2026-12-31 08:45.

## What Changes

- `.config/ci/verification.cue`: the `jdx/mise-action` pin moves from
  c722c743dbd892aaee8cd40b27c07c71f159aa28 (v5.7.0) to
  52c224d3fd1306f28093070a2459b5ad26d3fcf7 (v5.8.0).
- Adopters regenerate their CI projections from the model; no adopter file is edited here.

Pins that stay: `actions/checkout`, `actions/upload-artifact`, `astral-sh/setup-uv` and
`docker/login-action` in the same model are unchanged. No new supply parameter is added: the
action pin belongs to the model, not to each repository's declared supply.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes; `skip_specs: true` applies.

## Impact

- One declared CI model file (`.config/ci/verification.cue`); no product code, no schema and
  no accepted requirement changes.
- Adopters render the moved pin into their generated workflows at their next projection.
