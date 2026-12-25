---
title: >-
  A Lease revoke deletes its row under a lane ref created between the observation and the
  write
state: "open"
since: "v0.3.0-beta.1"
workaround: >-
  Take the preview immediately before the apply, and let no other process create a ref of that
  lane name in between.
---

`ethos lane lease revoke` reads the lane ref once, before the write, and then deletes the exact
expired row inside the store owner's transaction, which compares only the four coordinates. A ref
created between that read and the commit is therefore not seen: the apply passes and leaves a ref
with no Lease row. Reproduced on 2026-12-25 in a scratch test that creates the ref after the
command observed it absent: the apply reported `pass revoked`, the ref existed and the Lease read
`missing`.

The other Lease operations (`renew`, `resume`, `transfer`) take the same shape, so the repair
belongs to the shared owner `revoke_lease` in
`src/ethos/adapters/store/state/lease/lifecycle/effects.py`, which would re-read the ref inside its
transaction as `migrate_lease` and `acquire_or_recognize_lease` already do through their `recheck`
callback. The verb cannot close the window without duplicating that owner.
