---
title: "A `lane repair-paradigm` preview passes a plan that its apply's write admission refuses"
state: "open"
since: "v0.2.0-alpha.5"
workaround: >-
  Run `ethos lane prewrite` for the plan's paths before the apply to learn whether admission takes
  them (inferred from the source, not run).
---

`ethos lane repair-paradigm` previews its plan through `apply_carrier_edits`, which returns it as
`pass` and `planned` before any write admission (`src/ethos/adapters/mutation/carrier_edit.py:80`);
only the apply calls `prewrite_guard` and blocks with its gaps (`:237-259`). A plan whose paths
admission refuses therefore previews as passing and applies as `block` with `applied: false`, so
the preview promises a route that its own apply cannot take. A governed repository reported it on
2026-12-05 under v0.2.0-beta.13, with the removal of a specs-root placeholder; the source was read
at dev 1b38ef741 and at v0.2.0-alpha.5 on 2026-12-09, and nothing was run.
