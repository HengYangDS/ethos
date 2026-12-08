# Proposal

## Why

The docs registry verifies a declared retained original only when its working-tree mode is exactly
644, or exactly 755 for an executable original. That makes one umask part of the contract: a
checkout made under umask 077 writes the original as 600, and the registry refuses it with
`docs_metadata_invalid:<taxonomy>:retained_origin` although its bytes equal the origin commit's. On
2026-12-08 a governed repository's protected macOS runners, which run under umask 077, failed the
`docs-registry` gate this way on a tree whose content was right; mode 664 failed the same way and
only 644 passed.

## What Changes

- A retained original's mode verifies when no write bit is set for group or others, no setuid,
  setgid or sticky bit is set, and it carries an execute bit exactly when its origin commit records
  it executable (`100755`). Modes 600 and 644 verify a non-executable original; 700 and 755 verify
  an executable one.
- Unchanged: the path must be a regular file read through the no-follow chain, its bytes must equal
  the origin commit's blob, and the origin commit must exist. Any failure keeps the same gap id and
  message shape, and the paradigm keeps judging that file as an authored document.
- `repository-paradigm` gains the requirement "A retained original's mode verifies by its write
  and execute bits", and "A verified retained original is not an authored document" is restated so
  that its failing scenario names a mode that does not verify.

Not breaking for a checkout that verifies today: 644 and 755 still verify. A file that group or
others can write, that carries a special bit, or whose execute bits contradict its commit, is
refused as before; 600 and 700 now verify, and so do other read bits such as 640.

Out of scope: the read bits and the owner's write bit, which Git does not record; the umask of any
runner; every other reader of `read_regular_bytes`, which passes no mode.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: the requirement "A retained original's mode verifies by its write and
  execute bits" is added, and "A verified retained original is not an authored document" is
  restated.

## Impact

- Code: `src/ethos/adapters/repo/content/observation.py` (`read_regular_bytes` takes whether the
  file must be executable instead of one exact mode; `_verified_document_origins` passes it).
- Tests: `tests/unit/repository/test_paradigm_retained_origins.py` (the modes that verify and those
  that do not, and an origin commit that does not exist).
- Records: the changelog names the repair.
