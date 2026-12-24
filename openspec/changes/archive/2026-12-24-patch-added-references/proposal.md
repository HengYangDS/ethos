# Proposal

## Why

Patch admission judges every product reference that a patched file holds, also one that the file
held before. On 2026-12-24 a governed repository's own `ethos lane repair-paradigm --apply` was
refused for all 65 of its one-line edits, because three release notes among the pages had shown
`python -m pip install` since their first version. The edit touched one metadata line of each page.
ETHOS's mechanical repair then stops at text that it does not write, and the repository has to do
the same edit by hand.

The accepted requirement says what a patch "adds". The Change that wrote it,
`reference-grammar-owners`, meant more: "the touched carriers must own them". So this is a change of
a rule and not a repair.

## What Changes

- For a documentation page, patch admission judges the references that are new to the page and
  those that a line written by the patch names. A moved page is compared with its source, read
  where it stood.
- A reference that the patch brings to another page is judged there as before.
- A pipeline, a script, a manifest or a module answers for everything that it names whenever a
  patch touches it, as today.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: patch admission judges the references that a patch adds to a page.

## Impact

`src/ethos/adapters/admission/patch_admission.py`,
`src/ethos/repository/policy/references/observation.py`, their tests and `CHANGELOG.md`. Not
breaking: every patch that was admitted still is. The full proof goes on listing references that no
declaration owns as latent gaps.
