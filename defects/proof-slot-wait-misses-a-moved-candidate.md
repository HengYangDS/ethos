---
title: >-
  A full proof waiting for its repository's proof slot never sees the candidate move, so it runs to
  the end on a stale base
state: "open"
since: "v0.2.0-beta.15"
workaround: >-
  When `candidate/dev` moves while a lane's full proof waits at `proof_admission_waiting`, withdraw
  that proof by hand (its process tree, leaf to root, while it has no test children) and refresh the
  lane before queueing again.
---

`admitted_full_proof` (`src/ethos/adapters/gates/proof_slot.py`) checks `candidate_current` before
every poll and raises `candidate_base_stale` when the candidate is no longer in the head's history.
The check reads the candidate with `git rev-parse --verify --quiet refs/heads/candidate/dev^{commit}`
through `git_stdout`. Inside one invocation, `invocation_facts` shares every `rev-parse --verify`
read (`declared_read_shape` returns `"ref"`) until this process runs a Git command that may change
the repository. The wait loop runs none, so every poll returns the first value it read and the
check never fails, whatever another process does to the ref.

Observed 2026-12-13: the full proof of `work/20261213-docs-gate-installed-navigation` at
`b815d3490` waited at `proof_admission_waiting` (`slot_held`) from about 20:41 local. `candidate/dev`
moved to `3a0caa8b4` at 21:00:53, when another lane landed. The proof did not raise
`candidate_base_stale`. It was granted the slot after `waited_seconds: 1815.6` and ran its heavy
gates on the stale head. Run outside the proof at 21:12, the same `candidate_current` closure
answered `False` for that head.

Reproduced 2026-12-13 21:13 in a temporary repository: inside `invocation_scope()`, a
`rev-parse --verify --quiet refs/heads/cand^{commit}` read before and after another process moved
`cand` returned the old object both times; outside the scope the second read returned the new one.

The cost is a host slot held for a proof that cannot land: up to the whole heavy run, about 40
minutes for ETHOS. A repair reads the candidate without sharing (for example with its own
environment, which `sharing_key` never shares), or ends the sharing generation on each poll.
