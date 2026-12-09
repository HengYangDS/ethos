---
title: "An archive that the Change's own strict validation refuses names no native issue"
state: "open"
since: "v0.2.0-beta.11"
workaround: >-
  Run `openspec validate` on the Change, or `ethos lane prewrite` for the delta, to read the
  rejected requirement and rule.
---

When strict validation of the selected Change itself fails, `ethos lane archive-change` blocks
before any archive effect with `openspec_validation_failed:change:<change>` and no diagnostic: the
early return of `_archive_active_change` (`archive/command.py` lines 209 to 236 at dev 1b38ef741)
passes none, and an invalid item yields no `openspec_validation_issue` gap (`validation.py` line
143). Only a failure of the archive postimage carries the native issues (`effect.py` line 223), and
that is all the requirement "Archive validation failures carry the native issues" names. Only source
was read here; another session probed it on 2026-11-30, not re-run. The same early return is in
beta.11 and beta.12; earlier releases were not read.
