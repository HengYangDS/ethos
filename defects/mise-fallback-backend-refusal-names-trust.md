---
title: >-
  A package manager locked to a fallback backend is refused with Mise's advice to trust the root
state: "open"
since: "v0.2.0-beta.9"
workaround: >-
  Lock the package manager to the backend that Mise's registry selects (for npm, `aqua:npm/cli`) and
  install it, instead of a fallback backend such as `npm:npm` (not run here).
---

Under Mise 2026.11.15 or later, a repository that takes its package manager from `package.json` and
locks it to a backend that Mise's registry lists only as a fallback cannot resolve it: Mise ignores
the lock entry, warns, and suggests `mise trust`. ETHOS refuses any warning from `mise which` and
passes Mise's text on as `mise_supply_unavailable:<tool>:<text>`
(`src/ethos/adapters/toolchain/mise.py:345-348` at dev 1b38ef741), so a trusted root is told a step
that does not help, and nothing names the backend or the lock entry to regenerate. Another session
measured Mise's behaviour on 2026-11-30; here only the source and that run's output were read, at
dev and at v0.2.0-beta.9 and beta.10. No governed checkout used such a lock then. The trigger is
Mise's change; ETHOS's part is passing Mise's text on without naming the backend or the lock entry.
