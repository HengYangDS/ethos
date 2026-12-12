# Design

## Context

See `proposal.md` — Why. The facts that shape the approach, read from this host
on 2026-12-12:

- A tool call runs in a shell that descends from the session's own agent harness
  process: `zsh → .../Claude.app/Contents/MacOS/claude → disclaimer → Claude`.
  Eighteen harness processes run here, each carrying its own
  `CLAUDE_CODE_HOST_SESSION_ID=local_<uuid>` in its process environment
  (six sampled, six distinct ids).
- The caller can set any variable in its own shell, so the inherited
  environment of the ETHOS process is caller-declared exactly like
  `ETHOS_ACTOR`. The ancestor process's environment is not: a process cannot
  alter its parent's environment.
- The string comparison is used at every lane write: `work_lane_transition_gaps`
  (`change_overlay.py`), `lease/operation.py`, `lease/acquisition.py`
  (reacquire), `lease/takeover.py`, `landing.py`, `merge.py`.
- Recovery paths already exist: lease expiry (one day), authorized
  `lane lease takeover`, and `lane handoff transfer`. A lease generation is a
  persisted record; a takeover mints a new generation.

## Goals / Non-Goals

**Goals:**

- A lane write is admitted only to a process that descends from the session that
  holds the Lease, derived by ETHOS itself.
- One resolver owns "who is calling", and every admission point uses it; no
  second comparison stays on the raw string.
- Refusals name the actual holder identity and the transfer/takeover operation
  that would make the caller the holder.

**Non-Goals:**

- Distributed or provider fencing, and defending against a same-user process
  that deliberately leaves its lineage: a copy of a declared runtime's binary,
  named after it and given a forged marker, can become the caller's parent and
  present that session's derived identity. The mechanism raises the cost of
  copying a ref; it does not authenticate the binary.
- Making the holder ref human-meaningless: it stays the display label in status,
  handoff packages and receipts.

## Decisions

### D1 — Identity is derived from process ancestry, never inherited from the environment

A `HolderIdentity` resolver walks from the ETHOS process's own pid up through
`ppid` until it finds the nearest ancestor that carries a recognised agent
runtime marker, and reads that marker from **that ancestor's** environment (via
the platform's process table: `ps eww` on macOS, `/proc/<pid>/environ` on Linux).
The result is `(runtime, session_id)` plus the anchor's pid and start time as
evidence. Application processes above the harness (the desktop app) are never
the anchor, because all sessions share them.
The anchor must both be a declared runtime by its executable name and carry its
marker: a shell can export the marker into its own environment, and only the
executable identity keeps that export out of the anchor. A caller that runs a
copy of a runtime's binary under that runtime's name, with a forged marker,
makes the copy its own ancestor and so presents the session that marker names;
the resolver trusts the process table, and that boundary is stated in
Non-Goals rather than defended. The capability was surveyed with `tool-survey`
on 2026-12-12 before the first code file; its marketplace results cover no
process-ancestry identity reader.

Alternatives rejected: a secret file readable only by the holder (all of this
user's processes read every file, so it distinguishes nothing); a flock held by
a daemon per lane (a daemon per lane, and lock loss silently frees authority);
pid equality alone (pid reuse, and the shell dies with each call).

### D2 — The Lease record carries a holder binding; the ref stays a label

`LaneLease` gains `holder_binding = {runtime, session_id, control_pid,
control_started_at, recorded_at}`. Minting (`lane start`, `handoff transfer`,
`lease reacquire`, `lease takeover`) derives the binding from the minting process
and refuses when the declared `--holder-ref` contradicts it (the ref's session
segment must equal `session_id` where the runtime defines one). Admission
compares the derived `(runtime, session_id)` with `holder_binding.session_id`;
`holder_ref` equality is no longer evidence of anything.

The binding is stored beside the Lease, not in it: one row of
`lease_bindings (lane_ref, generation, binding_json)` per bound generation, read
by joining on the Lease's lane ref and generation. The `leases` relation keeps
its four columns, which every earlier ETHOS validates exactly and which every
session on the host reads through one shared state file; a fifth column would
make those releases refuse every Lease until they upgraded. A generation that a
release without this table mints, renews or moves reads as unbound, because no
binding row names its new generation. Alternative rejected: an added column on
`leases` (proved on a copy of this host's state on 2026-12-13 to break the
installed release for five other lanes).

### D3 — One admission function for every lane write

`work_lane_transition_gaps`, the lease operations, reacquire, takeover,
`landing` and `merge` call one `holder_gaps(lease, identity)` that returns
`lease_holder_mismatch:<holder>` (replacing `lease_actor_mismatch` where it
means identity) or `lease_binding_missing:<branch>` and, in the recovery field,
the exact `ethos lane handoff transfer` or `lane lease takeover` request. The
MCP server's self-actor guard (`surface/mcp/server.py`) uses the same resolver
so a long-lived MCP process does not re-admit a changed caller.

### D4 — Minting records the binding of the process that mints it

`lane start` and every takeover/reacquire record the derived identity of the
minting process. `handoff transfer` records the **target** session's binding
only when the target's identity can be derived; the transfer package names the
target ref, and the destination session re-anchors the lease on first write
under a one-time `handoff` admission that requires the derived identity to match
the package's target. No path copies a binding from somewhere else.

### D5 — A lease without a binding is refused, not upgraded in place

A pre-Change lease reports `lease_binding_missing:<branch>`. Recovery is the
holder running `lane lease rebind --authorize --apply` (a takeover-shaped mint
that keeps the holder ref but adds the binding), or the existing takeover.
Trust-on-first-write would reopen exactly the window this Change closes, so it
is rejected.

### D6 — Platforms without an ancestry source report a weaker basis

Where no process-table source exists (proved Windows support would need another
mechanism), the resolver returns `identity_basis: unavailable`; writes fall back
to the declared-ref comparison and the transition decision basis reports
`identity basis: declared`, not enforcement. macOS and Linux get the derived
basis. This is stated rather than papered over.

## Risks / Trade-offs

- [A restarted session process is a new identity and cannot write its lane] →
  recovery is `lease takeover` (authorized) and the refusal names it; a session
  restart mid-lane is already a coordination event, and the incident showed the
  cost of the alternative.
- [Reading `ps eww`/`/proc` env of an ancestor could leak a secret into
  diagnostics] → the resolver reads only the whitelisted session-marker
  variables and never copies the environment into output; evidence fields are
  the id, pid and start time only.
- [A harness upgrade renames its marker variable] → the marker set is one
  declared table with its reader, and a missing marker yields
  `identity_basis: unavailable` with a named gap, not silent admission.
- [Legacy leases block work until rebound] → the refusal is one command for the
  holder, and the migration runs on this host's lanes first.

## Migration Plan

1. The first mint under this Change creates `lease_bindings` in the shared state
   file; `leases` is not altered, so sessions still on the earlier release keep
   reading and writing their Leases unchanged.
2. After landing, existing active lanes report `lease_binding_missing` until
   their holder runs `lane lease rebind` (preview, then `--authorize --apply`).
3. Roll back by reverting the Change: the earlier release never reads
   `lease_bindings`, so the table is inert and the old check returns; the table
   may be dropped once no lane carries a binding.
4. Owners of agent workflows that passed another session's ref (this session's
   notes, `lease-actor-must-be-own-session`) update their instruction to derive
   or to use handoff.

## Open Questions

None that would change the specs or task order. The exact Windows mechanism,
if Windows writers are ever admitted, is a later change of its own.
