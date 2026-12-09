---
title: "A closeout refused for a diverged release mirror names a generic gap and its own apply"
state: "open"
since: "v0.2.0-beta.11"
workaround: >-
  Read the cause in the result's `accepted_update.stderr` instead of running the printed apply.
---

With `[release] mirror = "accepted_ff"`, a closeout whose present release branch is not an ancestor
of the candidate head raises `release_mirror_diverged` (`adapters/mutation/accepted/promotion.py`
line 440 at dev 1b38ef741); the handler at lines 281 to 288 turns any such error into the generic
gap `accepted_transition_invalid` and keeps the cause only in `stderr`. The closeout's next action
then falls to the last branch of its chain, `closeout_apply_command` (`application/land/closeout.py`
lines 170 to 179), so a blocked preview names its own apply for a gap that the apply cannot close.
Reported by the dmgr session from its run of 2026-11-30 under beta.12; here only source was read.
Whether any product step realigns a diverged mirror was not established.
