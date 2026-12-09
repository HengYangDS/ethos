---
title: "A hook install reports the rollback that it has just replaced, not the one it recorded"
state: "open"
since: "v0.2.0-beta.11"
workaround: >-
  Take the rollback from `ethos status` after the install, not from the install result's
  `data.rollback`.
---

An install first observes its binding, whose rollback guidance reads the ROLLBACK pointer
(`src/ethos/adapters/repo/hook/observation.py:109` and `:207`, reached from `activation.py:389`).
Then `_record_rollback` (`src/ethos/adapters/repo/hook/activation.py:123`, `:264-277`) points
ROLLBACK at the selection that the install replaced, but leaves `data.rollback` as observed; only a
released rollback is removed from it. The result's rollback command thus names the rollback from
before the install: in a peer's rebind from beta.11 to beta.12 it named beta.10, while ROLLBACK and
`ethos status` named beta.11. Read on dev 1b38ef741, not run; `_record_rollback` is absent from
v0.2.0-beta.10.
