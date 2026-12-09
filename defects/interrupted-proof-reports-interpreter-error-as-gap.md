---
title: "A proof ended by SIGTERM can report a Python runtime error as the repository's gap"
state: "open"
since: "v0.2.0-beta.7"
workaround: >-
  After a run that was withdrawn or terminated, read a gap such as `release unlocked lock` as the
  interruption, not as the repository's, and rerun the command.
---

Under `handle_termination` the command scope turns SIGTERM into `KeyboardInterrupt`
(`src/ethos/adapters/process.py:272-280`). Any `RuntimeError` that escapes a command, including, by
inference, one raised while that interrupt unwinds, is caught at the public boundary
(`src/ethos/application/console.py:138-139`); `_contract_failure` makes its message the first
required gap, with the next action "repair the reported gap and rerun the command" (`:160-197`). In
a peer's run, a full proof under `ethos host run` that was withdrawn with TERM answered `block` with
the gap `release unlocked lock`, which can lead the adopter to look for a repair in its tree. Which
lock was released unheld was not read and the run was not reproduced; the source was read on dev
1b38ef741 and at v0.2.0-beta.7, the first tag whose console handles termination.
