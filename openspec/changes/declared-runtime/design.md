# Design

## Context

See [the proposal](proposal.md). `_runtime_identity` returns an empty `HolderIdentity()` when the
nearest agent runtime carries no session marker, so `codex` is lost. `declared_identity_gap` looks
only at a derived caller, and `holder_gaps` compares a declared caller with the label alone.

## Goals / Non-Goals

**Goals:**

- A process observed under one declared agent runtime cannot act under another's ref.
- The refusal names the runtime it runs under, and its own ref when one is derived.

**Non-Goals:**

- A session marker for Codex, or a session id derived without one.
- Refusing a ref that names no declared runtime, such as a test actor `agent:test:case:...`.
- Detached runs of a session, whose lineage carries no agent runtime.

## Decisions

- **The rule is one function, asked from the two places that compare a ref with the caller.**
  `_another_runtime_gap` serves `declared_identity_gap`, which lane start, handoff and takeover
  ask, and `holder_gaps`, which every lane write asks. Alternative: one more check in each of the
  five callers, which drift apart.
- **Only a runtime that is declared in `AGENT_RUNTIMES` is named by a ref.** A ref whose kind or
  namespace is anything else names no runtime this boundary knows, and keeps the declared
  comparison. Alternative: every namespace is a runtime, which would refuse the test actors that
  the suite and governed repositories use under a real session.
- **The ref's runtime is read by the owner of that rule.** `ref_runtime` in `coordination.py`
  shares the position rule with `session_ref`, the kind for a non-`agent` ref and the namespace
  for an `agent` ref, for any instance kind, so an old task-form ref of another runtime is
  refused as well.
- **The runtime stays in the observed identity; the basis string does not change.** `derived`
  still means a session id was read, and the basis still reads `declared` or `unavailable` as the
  accepted requirement states. Alternative: a basis of `declared:<runtime>`, a second way to say
  what the gap and its step already say.

## Risks / Trade-offs

- [A Claude session that sends Codex to write in its lane] → it is refused and hands the lane over
  first; no role or rule on this host does that today.
- [A ref of a runtime not declared here under a declared session] → decided as before, on its
  label; it cannot equal a Lease holder ref that names a declared runtime, so it is a mismatch.
