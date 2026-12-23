# Proposal

## Why

A history rebuild that removes a declared trailer or closing paragraph leaves the blank lines that
stood around it, so the rebuilt message ends in blank lines. In DDWG that is every one of the 73
messages that end with the paragraph. DDWG's owner-decided rewrite removes the blank line too, and
ETHOS's accepted scenario forbids it. The rebuild also refuses any original that already holds a
peer marker, although DDWG's own redaction wrote five such lines with the marker of an item that
its record declares.

## What Changes

- A removed message item goes with its line break. The blank lines above it go as well when a blank
  line or the message's end follows it. A message whose last item was removed ends with its last
  kept line and one line break.
- An original may hold a marker that a declared span, host or path entry keys. A marker that no
  entry keys still refuses, by the same gap.

**BREAKING**: none. Counts, witnesses and pre-images do not change, so a landed version 1 record
stays valid as it is.

Out of scope: writing a rebuilt history. ETHOS has readiness only; the apply, the publication into
re-created peers, the release and the rollback are the second landing that DR-0024 names, in its
own Change. This Change alone lets no repository rewrite its history.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: what the rebuild transform leaves where a message item stood, and which
  marker in an original refuses.

## Impact

- `src/ethos/repository/paradigm/peer_identity.py`: the one reader of a message without its declared
  items, which the scan and the transform share.
- `src/ethos/adapters/repo/commit/rebuild/binding.py`: the marker check.
- Their tests, and `CHANGELOG.md`.
