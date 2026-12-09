---
title: "The lane start help shows a two-segment holder, and its refusal points back at that help"
state: "open"
since: "v0.2.0-beta.7"
workaround: >-
  Give `--holder-ref` four colon-separated segments, such as `agent:claude:session:<id>`: the first
  three start with a letter or digit and hold only letters, digits, `.`, `_` and `-`; the fourth
  holds no space or colon.
---

The help of `--holder-ref` reads "such as `agent:<id>`"
(`src/ethos/contracts/operations/lane.py:74`; the lease commands' `HOLDER`,
`src/ethos/contracts/operations/lease.py:26`, says the same), but `HolderRef.parse` requires four
non-empty segments (`src/ethos/contracts/coordination.py:51-66`). A holder written as the help shows
is refused `holder_ref_invalid`, and the refusal's next action is `ethos lane start --help`
(`src/ethos/adapters/mutation/lane_lifecycle/start.py:365-370`), which shows the same example.
Reported from a governed repository on 2026-12-05; the source was read at dev 1b38ef741 on
2026-12-09, and nothing was run. The help text first appears in v0.2.0-beta.7; the four-segment rule
is older.
