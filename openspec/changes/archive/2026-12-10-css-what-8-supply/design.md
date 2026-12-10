## Context

See proposal.md - Why. Registry metadata read on 2026-12-10:

- `css-what` latest is 8.1.0; the advisories' affected ranges end below it.
- `svgo` latest is 4.1.0, the version this repository declares. It depends on
  `css-what ^7.0.0` directly and on `css-select ^6.0.0`, which declares
  `css-what ^7.0.0`.
- `css-select` latest is 7.0.0, the first release declaring `css-what ^8.0.0`.
  It also moves `domhandler` to `^6.0.1`, `domutils` to `^4.0.2` and
  `nth-check` to `^3.0.1`.

No `svgo` release declares `css-what ^8`, so upgrading `svgo` cannot lift the
finding.

## Goals / Non-Goals

- Goal: the lock resolves `css-what` at 8.1.0 everywhere it appears, and the
  dependency gate stops blocking.
- Non-goal: moving `css-select` or `svgo` to a new major.

## Decisions

- **Override `css-what` alone.** The repository already forces `glob`,
  `minimatch` and `tar` past the ranges of the npm bundle that ships them; an
  override is its established device for a transitive fix whose parent has not
  released. The alternative, `css-select` 7.0.0, would also pull three further
  majors into the tree for no advisory gain.
- **Fall back to `css-select` 7 if `svgo` breaks.** `css-select` 6 declares
  `^7.0.0`, so forcing 8.1.0 crosses a declared range. The asset-validation
  gate runs `svgo` over the brand assets and is the acceptance that it still
  works; if it fails, the next step is `css-select` 7.0.0 with `css-what` 8.1.0.

## Risks / Trade-offs

- [A future `svgo` release may need a different `css-what`] → remove the
  override when `svgo` declares `^8`, as with the existing three.

## Open Questions

None.
