# Proposal

## Why

A history rebuild must replace a private-class host followed by a path of one segment, as in an
address of a versioned API endpoint. The shared scan treats a one-segment path as public text
that never counts alone, so the host followed by that segment stays an undeclared occurrence and
readiness refuses the record. A repository that prepares a rebuild holds this shape in a test
table, and no record can carry it today.

## What Changes

- A one-segment path declared in a typed span replaces the host, its optional port and that
  segment together, only where the segment follows the declared host; the same word elsewhere
  stays.
- A `paths` entry of one segment and a `retain` prefix of one segment still refuse, as before.
- Typed spans, their witnesses and counts are unchanged: the shared grammar already offers a
  host-with-path candidate, and such a span binds through its own digest.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: a rebuild record may declare a one-segment path inside a typed span
  after a declared host; a path entry of one segment still refuses.

## Impact

The shared identity scan and its rebuild consumers: entry resolution, readiness counts and
discovery, and the transform. No record field changes and no reader needs a new rule.
