# Proposal

## Why

GitHub and the Citation File Format fix the name `CITATION.cff` at the root of a repository; a
citation file under any other name is not read. The repository paradigm's root catalog does not
admit it, so `ethos lane prewrite` refuses a governed repository's root `CITATION.cff` with a
`root-catalog` gap whose repair is to remove the file or move it under a product directory. That
refusal reached practice on 2026-12-12: rethinking-work's own record asks for the file (its owner's
word of 2026-11-26, re-checked and confirmed by the owner on 2026-12-12), and the lane could not be
written until the catalog admits it.

## What Changes

- The root catalog's entry documents admit `CITATION.cff`. As an entry document it is also a fixed
  name, so the naming rule leaves its spelling alone.
- Nothing becomes required: a repository without a citation file reports no gap.
- The `repository-paradigm` specification's root transport requirement gains the scenario that
  admits the file.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: the root catalog's entry documents include `CITATION.cff`, and a tracked
  citation file at the root is admitted rather than refused.

## Impact

Governed repositories may track `CITATION.cff` at their root. The file stays optional, and no
existing repository changes. Out of scope: generating a citation file, any runtime reader of its
content, and Forge-side citation display.
