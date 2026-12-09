---
title: "A closeout refused for a diverged release mirror names a generic gap and its own apply"
state: "open"
since: "v0.2.0-beta.7"
workaround: >-
  Read the cause in the result's `accepted_update.stderr` instead of running the printed apply.
---

With `[release] mirror = "accepted_ff"`, a closeout whose present release branch is not an ancestor
of the candidate head raises `release_mirror_diverged`
(`src/ethos/adapters/mutation/accepted/promotion.py:440` at dev 1b38ef741); the handler at lines 281
to 288 turns any such error into the generic gap `accepted_transition_invalid` and keeps the cause
only in `stderr`. The closeout's next action then falls to the last branch of its chain,
`closeout_apply_command` (`src/ethos/application/land/closeout.py:170-179`), so a blocked preview
names its own apply for a gap that the apply cannot close. Reported from a governed repository's run
of 2026-11-30 under v0.2.0-beta.12; here only the source was read. The fallback first appears in
v0.2.0-beta.7; the refusal and its handler are older. Whether any product step realigns a diverged
mirror was not established.
