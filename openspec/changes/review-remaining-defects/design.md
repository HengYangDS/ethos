# Design

## Context

See [the proposal](proposal.md). `admitted_full_proof` asks `candidate_current` on every turn of its
wait and never after it grants the slot. `run_gate_graph` then runs the remaining gates; its loop
already wakes at a fixed interval while gates run, so that an interrupt reaches it.

## Goals / Non-Goals

**Goals:**

- Stop a full proof soon after its lane can no longer land, a running gate included.
- Give each rule one owner: the gate model and its schema refuse the same strings.

**Non-Goals:**

- Reusing a proof across a moved base.
- Changing what a proof attests, or judging a proof that has already ended.

## Decisions

- **The graph loop asks, not each gate.** The test gate alone takes most of a proof, so a question
  asked only between gates would let it run to its end. The loop already wakes while gates run; it
  asks there whether the run is still wanted and ends it through the path an interrupt takes.
  Alternative: a watcher thread in the slot's context, rejected because a second thread would need
  its own way to end the gates.
- **The question stays with the proof slot.** `candidate_current` already answers it, with a read
  that sees another lane's landing. `landing_guard` asks it at most once every 15 seconds, although
  the loop wakes four times a second, and raises the same `candidate_base_stale` as the wait. The
  runner knows no candidate.
- **The gate model states the floor the schema states.** One constrained string type in
  `contracts/gates.py` carries the minimum length, and one test compares the two floors field by
  field, so a later field cannot differ unseen.
- **A digest is a digest.** The record reader admits a record only when its value is a SHA-256
  digest, through `is_sha256_hex`, and the script is hashed through `file_sha256`.
- **A root names a directory by its slash.** Every declared root but one ends in a slash, and that
  one names a file.

Two findings are refused:

- **`RetirementOperation.tree` stays.** Nothing reads it, but it is part of a stored request that is
  bound by its digest and validated again when a retirement continues. Removing it would make an
  unfinished request unreadable, to save one Git read.
- **An empty remote head on an issue-data push cannot arrive.** The pre-push hook demands four
  fields, the publication preview skips a peer whose ref it did not observe, and the publication
  request admits only a full object identity.

## Risks / Trade-offs

- [A proof that would have passed is ended] → it could not land, and its lane has to refresh and
  prove again in any case.
- [An adopter declares a gate with an empty name] → no governed checkout on this host does, and
  the published schema already refuses it.
