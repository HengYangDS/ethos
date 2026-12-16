---
title: "The paradigm report opens a tracked carrier that is a pipe or a link and may never finish"
state: "open"
since: "v0.2.0-beta.1"
workaround: "Track no link, pipe or device at a paradigm carrier's path."
---

`tracked_text` in `src/ethos/repository/paradigm/gap.py` reads every tracked carrier that an
obligation asks for with `read_text`, which follows a link and opens a pipe. A carrier that is a
pipe blocks the report, and with it `ethos status` and the proof; a link may also lead outside the
tree. Run on `dev` cdb51d469 on 2026-11-27: `tracked_text` on a pipe did not return within five
seconds. The function reads the same way since `v0.2.0-beta.1`. The repair plan's reader,
`carrier_text` in `src/ethos/repository/paradigm/gap.py`, no longer has it: since `04cf02098` it
refuses a link and reads only a regular file, having had the defect when read on `dev` 8a60f0c90
and at `v0.2.0-beta.14`, 2026-12-09. None of the 30 checkouts with an ETHOS profile on this host
tracks a link (2026-11-27).
