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

The binding is stored beside the Lease, not in it: one row per lane in
`lease_bindings (lane_ref, holder_ref, generation, binding_json)`, read by
joining on all three of the Lease's lane ref, holder ref and generation. The
`leases` relation keeps its four columns, which every earlier ETHOS validates
exactly and which every session on the host reads through one shared state
file; a fifth column would make those releases refuse every Lease until they
upgraded. A generation that a release without this table mints, renews or moves
reads as unbound, because no row names its new holder and generation together;
every mint replaces the lane's row in the same transaction, and a revoke, a
rename or a rebuilt Lease relation removes it, so a row left behind by an
earlier release never attaches to a later Lease. Alternative rejected: an added
column on `leases` (proved on a copy of this host's state on 2026-12-13 to break
the installed release for five other lanes).

### D3 — One admission function for every lane write

`work_lane_transition_gaps`, the lease operations, reacquire, takeover,
`landing` and `merge` call one `holder_gaps(lease, identity)`. It returns
`lease_holder_mismatch:<branch>` when the declared label is not the holder's
(replacing `lease_actor_mismatch`), `lease_binding_missing:<branch>` when the
Lease carries no binding, and `lease_binding_mismatch:<branch>` when the
binding names another session; a refusal carries every gap that applies, and
each handler passes them all on. The recovery field names the handoff to the
caller for a label mismatch, the rebind preview for a missing binding, and the
lane's status for a binding of another session, whose only recovery is an
authorized takeover. The MCP server's self-actor guard (`surface/mcp/server.py`)
uses the same resolver so a long-lived MCP process does not re-admit a changed
caller. `lane start` decides the same gaps before its preview and before it
creates any ref, Lease or worktree.

### D4 — Minting records the binding of the process that mints it

`lane start` and every takeover/reacquire record the derived identity of the
minting process. `handoff transfer` mints the **target's** generation unbound,
because the source cannot derive the target's identity; the target re-anchors
it with `lane lease rebind`. A renew, resume or rename by a caller without a
derived identity keeps the binding the generation already had, so the holder's
own detached run does not strip it. No path takes a binding from another lane
or another holder.

### D5 — A lease without a binding is refused, not upgraded in place

A pre-Change lease reports `lease_binding_missing:<branch>`. Recovery is the
holder running `lane lease rebind --authorize --apply`, which keeps the four
coordinates and adds the binding, or the existing takeover. Rebind is admitted
only when the recorded ref names exactly the session the caller's lineage
carries, in either shape a runtime uses (`agent:claude:session:<id>` or
`claude:desktop:session:<id>`); a ref that names another session, a different
spelling of the same id, or no session (`lease_rebind_ref_not_own_session`)
moves by takeover. Without that rule any session presenting the label could
bind the lane to itself, which is trust-on-first-write and reopens exactly the
window this Change closes. A rebind that finds the generation bound to another
session by a concurrent rebind refuses (`lease_rebind_raced`) rather than
reporting success.

### D6 — A caller without a derived identity is admitted on the declared basis

The derived check binds callers whose lineage carries a declared runtime's
marker. Every other caller keeps the declared-ref comparison, and the
transition decision basis says so: `identity basis: unavailable` where no
process table can be read (Windows would need another mechanism), and
`declared` where the table was read but no ancestor is a declared runtime with
its marker. That second class includes the holder's own detached runs (a full
proof or a landing chain launched as a launchd job outlives the session's
process tree), runtimes without a declared marker such as Codex, and a process
that left its lineage on purpose, which Non-Goals already exclude.

Refusing those callers against a bound Lease was rejected: the proof issuer
(`mutation/proof.py`) and the landing admission run the same holder check, so
every detached proof and landing of a bound lane would be refused, and the only
alternative identity for them, a label, is what this Change stops trusting. The
extension, when a detached writer must be refused too, is a delegation the
derived holder records for one detached root process (its pid and start time,
for one lane and generation), read by `holder_identity` as that root's identity;
it joins at `holder_gaps` and `minted_binding` and changes no other caller.

## Risks / Trade-offs

- [The identity is the session, not the process] → admission compares the
  runtime and session id, so a session the application resumes after a restart
  keeps writing its lane; a new session is a new identity and needs a handoff
  or a takeover, and the refusal names it. The anchor's pid and start time are
  evidence in the binding and are re-checked only by the long-lived MCP
  process.
- [Reading `ps eww`/`/proc` env of an ancestor could leak a secret into
  diagnostics] → the resolver reads only the whitelisted session-marker
  variables and never copies the environment into output; evidence fields are
  the id, pid and start time only.
- [A harness upgrade renames its marker variable] → the marker set is one
  declared table with its reader. Until it is updated, that runtime's sessions
  are admitted on the declared basis (D6) and every decision reports
  `identity basis: declared`, so the lapse is visible rather than silent; a
  Lease they mint in that window is unbound.
- [Each derivation reads the whole process table] → about 0.077 s per call
  with 1,189 processes on this host (2026-12-13); a command derives a few
  times, and the long-lived MCP process derives once and re-reads only its
  anchor.
- [A decision reads the lineage twice: once to admit, once to report its
  basis] → both reads walk the same process's ancestors, which change only
  when an ancestor exits and the process is re-parented. In that window the
  report can say `declared` for an admission that compared the binding; the
  admission itself is never weaker than either read, so the cost of one more
  0.077 s read was not paid to close it.
- [Legacy leases block work until rebound] → the refusal is one command for the
  holder, and the migration runs on this host's lanes first.

## Migration Plan

1. The first mint under this Change creates `lease_bindings` in the shared state
   file; `leases` is not altered, so sessions still on the earlier release keep
   reading and writing their Leases unchanged.
2. After landing, existing active lanes report `lease_binding_missing` until
   their holder runs `lane lease rebind` (preview, then `--authorize --apply`).
   A Lease whose ref spells the session differently from its marker cannot
   rebind and moves by takeover, or retires first; on 2026-12-13 two of this
   host's five Leases name a bare uuid where the marker reads `local_<uuid>`.
3. Roll back by reverting the Change: the earlier release never reads
   `lease_bindings`, so the table is inert and the old check returns; the table
   may be dropped once no lane carries a binding.
4. Owners of agent workflows that passed another session's ref (this session's
   notes, `lease-actor-must-be-own-session`) update their instruction to derive
   or to use handoff.

## Open Questions

None that would change the specs or task order. The exact Windows mechanism,
if Windows writers are ever admitted, is a later change of its own.
