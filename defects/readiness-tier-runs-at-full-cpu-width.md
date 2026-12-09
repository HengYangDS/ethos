---
title: "The readiness tier of a proof runs at the host's full CPU width, outside any ticket"
state: "open"
since: "v0.2.0-beta.10"
workaround: >-
  Run the command as the child of a host ticket (`ethos host run --wait <seconds> --root
  <repository> -- ethos prove --readiness --execute`); the width itself cannot be lowered.
---

`ethos prove --readiness --execute` and `ethos prove --host --execute` run the readiness tier
before host admission, one gate per CPU at once: the capacity is `max(1, os.cpu_count() or 1)`
(`src/ethos/application/proof/host.py:164` and `:273`), the width of the gate pool's
`ThreadPoolExecutor` (`src/ethos/adapters/gates/runner.py:435`). No option or declaration lowers
it; the archived design `readiness-before-admission` says no readiness gate needs host capacity
today. A host that counts the tier as heavy work has no way to narrow it. A peer measured one
adopter's 11-gate tier at 2.17 cores over 24.8 s; the source was read on dev and nothing was run.
Tags before v0.2.0-beta.10 were not read.
