+++
title = "A release ref moved outside ETHOS previews a continuation its apply refuses"
state = "open"
since = "v0.2.0-beta.13"
fixed_in = ""
workaround = "Restore the release ref to `previous` before requesting the release again; ETHOS holds no intent for a move it did not make."
+++

When something other than ETHOS moves the release ref to the requested `head`, the next tagless
release preview reports `ready_to_release` because a linked worktree still needs its sync, and the
apply refuses `git_effect_recovery_intent_missing` because no ETHOS recovery intent or effect
Attestation exists for that ref move. The preview's `next_action` names the same release command,
so the reader is told to repeat a step that cannot run.

Found by the independent review of `release-resumes-pending-worktree-sync` on 2026-12-06. The
base release reported the same refusal; the archived `release-unchanged-result` fix reported
`unchanged` for this state instead, which hid the missing ETHOS evidence. A preview that reads the
recovery intent before promising a continuation would close it.
