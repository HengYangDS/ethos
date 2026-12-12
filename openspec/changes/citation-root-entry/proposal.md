# Proposal

## Why

GitHub and the Citation File Format read a repository's citation file by the fixed name
`CITATION.cff` at its root. The repository paradigm's root catalog does not admit that name, so
`ethos lane prewrite` refuses a governed repository's root `CITATION.cff` with a `root-catalog` gap
whose repair is to remove the file or move it under a product directory. The refusal reached
practice on 2026-12-12: rethinking-work's record asks for the file, and its lane cannot write it
until the catalog admits it.

## What Changes

- The root catalog's entry documents admit `CITATION.cff`. The root is judged by the catalog
  alone; as an entry document the name is also fixed, so a `CITATION.cff` deeper in a tree keeps
  its spelling too.
- Nothing becomes required: a repository without a citation file reports no gap for it.
- The Unreleased entry gains an Added line.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The requirement "The root carries only protocol entries" defers its list of entry documents
to the packaged paradigm catalog; only that catalog's data changes, so `skip_specs: true` applies,
as it did for the community health documents (`2026-11-11-root-community-documents`).

## Impact

`src/ethos/contracts/paradigm/paradigm.toml`, `tests/unit/repository/test_paradigm_report.py` and
`CHANGELOG.md`. Governed repositories may track `CITATION.cff` at their root; the file stays
optional, and no existing repository changes. Out of scope: generating a citation file, any reader
of its content, and a Forge's citation display.
