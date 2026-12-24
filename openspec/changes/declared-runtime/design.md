# Design

## Context

See [the proposal](proposal.md). `_runtime_identity` returns an empty `HolderIdentity()` when the
nearest agent runtime carries no session marker, so `codex` is lost. `declared_identity_gap` looks
only at a derived caller, and `holder_gaps` compares a declared caller with the label alone.

## Goals / Non-Goals

**Goals:**

- A process observed under any agent runtime cannot act under a ref that names another runtime.
- The runtimes ETHOS observes are one declared table; adding a runtime is one row.
- The refusal names the runtime it runs under, and its own ref when one is derived.

**Non-Goals:**

- A session marker for Codex, or a session id derived without one.
- Detached runs of a session, whose lineage carries no agent runtime.

## Decisions

- **The rule is one function, asked from the two places that compare a ref with the caller.**
  `_another_runtime_gap` serves `declared_identity_gap`, which lane start, handoff and takeover
  ask, and `holder_gaps`, which every lane write asks. Alternative: one more check in each of the
  five callers, which drift apart.
- **Every ref names a runtime; an observed caller acts only under its own.** `_another_runtime_gap`
  compares the ref's runtime with the observed one for every observed caller, with no membership
  test on a runtime list. Alternative: refuse only runtimes the table declares, which would leave
  any other label, a test actor `agent:test:case:...` included, admitted under a real session on
  its label. The suite and its fixtures are changed to name the runtime they observe, not the
  rule.
- **One table declares the runtimes.** `RUNTIME_MARKERS` maps each runtime's accounting name to
  the variable it sets for its own session, empty when it declares none; `AGENT_RUNTIMES` and
  `SESSION_MARKERS` are derived from it. Adding a runtime is one row, and no rule below names a
  runtime. Alternative: one set of runtimes and a separate marker map, which lets the two disagree
  and makes a new runtime a change in two places.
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
- [A ref whose runtime segment names something that is not a runtime, such as a test actor
  `agent:test:case:...`] → refused when a runtime is observed; a caller with no runtime above it
  keeps the declared comparison. Tests that observe a runtime name it in their refs, and the suite
  observes no runtime unless a case fixes one.
