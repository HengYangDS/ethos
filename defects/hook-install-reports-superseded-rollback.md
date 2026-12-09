---
title: "A hook install reports as its rollback the selection that the install replaced"
state: "open"
since: "v0.2.0-beta.11"
workaround: >-
  Take the rollback from the result's `data.rollback_supply` or from `ethos status` after the
  install, never from `data.rollback`.
---

An install first observes its binding, whose rollback guidance reads the ROLLBACK pointer
(`src/ethos/adapters/repo/hook/observation.py:109` and `:207`, reached from `activation.py:389`).
Then `_record_rollback` (`src/ethos/adapters/repo/hook/activation.py:123`, `:264-277`) points
ROLLBACK at the preserved predecessor and adds `rollback_supply`, but leaves `data.rollback` as
observed; only a released rollback is removed from it. The result's rollback command thus names
the old rollback: in a peer's rebind from beta.11 to beta.12 it named beta.10 while ROLLBACK and
`ethos status` named beta.11; the beta.11 rebind showed the same. Read on dev 1b38ef741, not run.
