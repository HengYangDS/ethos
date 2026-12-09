---
title: "A `lane repair-paradigm` preview passes a plan that its apply's write admission refuses"
state: "open"
since: "v0.2.0-alpha.5"
workaround: >-
  None known: the preview does not show the patch that the apply's admission also checks; the apply
  reports admission's gaps before it writes anything.
---

`ethos lane repair-paradigm` previews its plan through `apply_carrier_edits`, which returns it as
`pass` and `planned` before any write admission (`src/ethos/adapters/mutation/carrier_edit.py:80`);
only the apply calls `prewrite_guard` with the plan's paths and patch, and returns admission's own
verdict with `applied: false` when admission does not pass (`:237-259`). A plan whose paths
admission refuses therefore previews as passing and is refused at its apply, so the preview promises
a route that its own apply cannot take. Reported from a governed repository on 2026-12-05 under
v0.2.0-beta.13, with the removal of a specs-root placeholder; the source was read at dev 1b38ef741
and at v0.2.0-alpha.5 on 2026-12-09, and nothing was run.
