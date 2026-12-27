# Design

## Context

See the proposal. The shared identity scan (`peer_identity.py`) admits a path as identity only
from two segments up: one segment is generic text that would take a marker wherever it appears.
A declared host followed by `/` and a segment outside the retain set is therefore `manual`, and
readiness refuses it as `rebuild_undeclared_after_host`. The rebuild record already has the typed
`spans` entry kind, and discovery already offers the host, its port and each leading path prefix
as one candidate, so a span digest can name exactly a host, an optional port and one segment.

## Goals / Non-Goals

**Goals:**

- A declared typed span of a host, its optional port and one path segment replaces only that
  host-bound prefix, with the count and witness of the existing occurrence model.
- One segment never becomes an identity on its own: standalone occurrences stay, and a `paths`
  entry of one segment still refuses.

**Non-Goals:**

- One-segment `retain` prefixes; a retain prefix keeps public bytes, and its two-segment rule
  stays.
- A one-segment path after an scp colon or inside a percent-encoded run; neither shape needs it.

## Decisions

### D1. Single-segment declared paths become host-bound trails

`Feed.of` routes a normalized declared path without `/` into a new `trails` tuple instead of
dropping it. `Feed.bound_paths()` returns whole paths and trails, longest first, and only
`_spanned` reads it; `_paths` and `_scp` keep reading whole paths alone. The scan therefore
matches a trail only right after a declared host with its optional port, as the existing `prefix`
span whose path is that segment.

Alternatives rejected:

- Allowing one-segment `paths` entries generally: `/v1` or `/team` would take a marker in every
  file, including public API versions and directory names.
- Allowing a one-segment `retain` prefix: a retain prefix is clear public text after a host, and a
  single generic segment does not establish that the rest is public; the record could keep a
  private project name in clear.
- A new record entry kind: the typed span already carries host, port and path, and discovery
  names that prefix; a second kind would duplicate it.

### D2. No new gap and no readiness change

A declared trail binds like any span: its digest resolves among the discovered host-with-path
candidates, its count and witness are the occurrence model's, and its host is admitted as any
span's host is. A retain prefix whose first segment is a declared trail refuses as a declared
item, so the trail never silently takes a prefix the owner asked to keep. The existing
`rebuild_undeclared_after_host` gap still refuses a segment after a host that no span declares.

## Risks / Trade-offs

- A declared trail lengthens the replaced span by one segment; that segment stays only by the
  owner's declaration in the record, as a multi-segment path does.
- Any single segment can be declared this way; the record still needs a witness, a count and the
  key, so a mistaken trail shows in readiness before apply.
