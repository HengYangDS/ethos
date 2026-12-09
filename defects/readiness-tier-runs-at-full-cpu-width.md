---
title: "The readiness tier of a proof may run one gate per CPU at once, outside any ticket"
state: "open"
since: "v0.2.0-beta.9"
workaround: >-
  Run the command as the child of a host ticket (`ethos host run --wait <seconds> --root
  <repository> -- ethos prove --readiness --execute`); the width itself cannot be lowered (not run
  here).
---

`ethos prove --readiness --execute` and `ethos prove --host --execute` run the readiness tier before
host admission, with up to one gate per CPU at once: the capacity is `max(1, os.cpu_count() or 1)`
(`src/ethos/application/proof/host.py:164` and `:273`), the ceiling of the gate pool's
`ThreadPoolExecutor` (`src/ethos/adapters/gates/runner.py:435`); how many run together depends on
which gates are ready. No option or declaration lowers it; the archived design
`readiness-before-admission` says no readiness gate needs host capacity today. A host that counts
the tier as heavy work has no way to narrow it. A peer measured one adopter's 11-gate tier at 2.17
cores over 24.8 s. The source was read on dev and at v0.2.0-beta.9, nothing was run, and earlier
tags were not read.
