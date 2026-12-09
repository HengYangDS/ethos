---
title: "An archive that the Change's own strict validation refuses names no native issue"
state: "open"
since: "v0.2.0-beta.8"
workaround: >-
  Run `openspec validate` on the Change, or `ethos lane prewrite` for the delta, to read the
  rejected requirement and rule (not run here).
---

When strict validation of the selected Change itself fails, `ethos lane archive-change` blocks
before any archive effect with `openspec_validation_failed:change:<change>` and no diagnostic: the
early return of `_archive_active_change`
(`src/ethos/adapters/mutation/lane_lifecycle/archive/command.py:209-243` at dev 1b38ef741) passes
none, and an invalid item yields no `openspec_validation_issue` gap
(`src/ethos/adapters/openspec/lifecycle/validation.py:143`). Only a failure of the archive postimage
carries the native issues (`src/ethos/adapters/mutation/lane_lifecycle/archive/effect.py:223`), and
that is all the requirement "Archive validation failures carry the native issues" names. Another
session probed it on 2026-11-30; here only the source was read, at dev and at v0.2.0-beta.8 to
beta.12, and tags before beta.8 were not read.
