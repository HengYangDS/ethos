---
title: >-
  The hosted artifact retention is written in two files and declared in neither paradigm nor binding
state: "open"
since: "v0.2.0-beta.11"
workaround: >-
  Change the retention in both `.config/ci/verification.cue` and `.config/ci/pipeline.cue` together.
---

The owner set the retention of hosted CI artifacts to 14 days on 2026-11-14. ETHOS writes the value
twice: in the common CI model that it ships to every governed repository
(`.config/ci/verification.cue`) and in its own pipeline declaration (`.config/ci/pipeline.cue`). The
paradigm declares no retention, so nothing reports a governed repository or ETHOS itself when the
two copies differ. Read in the source on 2026-11-27 and on `dev` 8a60f0c90 on 2026-12-09; not run.
Neither file holds the value at `v0.2.0-beta.10`.
