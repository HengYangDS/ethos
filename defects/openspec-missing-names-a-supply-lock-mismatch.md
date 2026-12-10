---
title: "A mismatched Node package supply is reported as a missing OpenSpec CLI"
state: "open"
since: "v0.2.0-beta.1"
workaround: >-
  Unset `ETHOS_NODE_PACKAGE_SUPPLY` and let the repository's own `node_modules`, prepared by
  `mise run bootstrap`, stand as the supply. Where a shared supply must stay, compare its
  `.package-lock.json` with the repository's `package-lock.json` before relying on any result: one
  that differs produces this gap, and every OpenSpec gate on that run reads it as a missing CLI.
---

When the prepared Node package supply does not match the repository's `package-lock.json`,
`resolve_node_package_supply` refuses with `node_package_supply_lock_mismatch`, but the result names
`openspec_official_cli_missing` instead, and no OpenSpec gate can say what actually failed.

The cause is lost in `_source_runtime` of the OpenSpec adapter
(`src/ethos/adapters/openspec/cli.py`): it calls the resolver inside `try:` and catches
`ValueError:`, returns `None`. `OutcomeError`, the type of every refusal, is a `ValueError`
subclass, so the resolver's gap is dropped and nothing records it. `openspec_base_command` then
falls through to the bundled distribution entry, which returns `None` when it does not verify
either, and each caller names `openspec_official_cli_missing`: once in `openspec_base_command`'s
batch transport, once in `openspec_validation_report`. The same swallow covers
`node_package_supply_unavailable`, `node_package_supply_path_not_absolute` and
`node_package_supply_lock_invalid`.

Reported from one governed repository on 2026-12-10: a lane refreshed onto a moved
`package-lock.json` still carried the main checkout's `ETHOS_NODE_PACKAGE_SUPPLY`, whose lock
differed. Fourteen single gates reported `openspec_official_cli_missing`; dropping the variable,
so that the lane's own supply was used, made them pass with no other change. The same session read
the variable as a supply question only after an hour.

The refusal is correct and deliberate: a shared supply whose lock differs from the repository's is
not that repository's supply, and the product does not silently fall back. Only the reporting is at
fault: the gap that names the cause is raised, caught and discarded, and the gap that survives
names a different layer.

A repair belongs to the supply resolution and the OpenSpec adapter (re-raise, chain the refusal as
the cause, or add it to the gaps) and needs its own Change and proof.
