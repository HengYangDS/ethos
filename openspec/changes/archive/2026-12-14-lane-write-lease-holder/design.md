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
`ppid` to the nearest ancestor that is a declared agent runtime, and reads that
runtime's session marker from **that ancestor's** environment. The read has two
steps. The process table carries pid, parent, start time and executable name
only (`ps -axo pid=,ppid=,lstart=,ucomm=` on macOS, `/proc/<pid>/stat` and
`comm` on Linux); the environment is then read for the runtime ancestors the
walk reaches, one process at a time (`ps eww -p <pid>`, `/proc/<pid>/environ`),
and only the marker variable is kept. No other process's environment is read.
The result is `(runtime, session_id)` plus the anchor's pid and start time as
evidence. Application processes above the harness (the desktop app) are never
the anchor, because all sessions share them. The nearest runtime ends the walk,
whatever it carries. Its marker gives the derived identity. A runtime that
declares no marker, or a Claude runtime without one, gives none (D6), so a Codex
session started inside a Claude session is never taken for that Claude session.
A runtime whose environment cannot be read, like a process table that cannot be
read at all or a missing entry on the way to the runtime (the caller's own
included; only a parent of 0 or 1 ends the walk without one), makes the identity
unavailable rather than passing the walk to its parents, whose session is
another's. The one observation that produced the
identity carries that unavailability, so a reader that fails once and succeeds
on a second read never decides a bound Lease on its label. The accounting name
is the table's last column and may contain spaces.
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
`lease_bindings (lane_ref, holder_ref, generation, expires_at, binding_json)`,
read by joining on all four of the Lease's coordinates. The
`leases` relation keeps its four columns, which every earlier ETHOS validates
exactly and which every session on the host reads through one shared state
file; a fifth column would make those releases refuse every Lease until they
upgraded. A generation that a release without this table mints, renews or moves
reads as unbound, because no row names its new coordinates; every mint
replaces the lane's row in the same transaction, and a revoke, a rename or a
rebuilt Lease relation removes it, so a row left behind by an earlier release
never attaches to a later Lease. The expiry is part of the key because an
earlier release that revokes a Lease and mints the lane again can repeat its
holder and generation, while the expiry carries the mint's clock time to the
microsecond. A row whose binding cannot be read as one names no session: the
Lease's own coordinates still decide its state, and its record says
`holder_binding_unreadable`. A derived caller finds the binding missing and
recovers by rebind; reacquire cannot recognize the generation as its own
(`lease_binding_missing`); a caller whose identity is unavailable is refused as
against any bound Lease (D3); a declared caller is decided on its label, as it
is against a readable binding (D6). A damaged row so costs its holder a rebind,
never a lane that cannot be read. Alternative rejected: an added
column on `leases` (proved on a copy of this host's state on 2026-12-13 to break
the installed release for five other lanes).

### D3 — One admission function for every lane write

`work_lane_transition_gaps`, the current-authority projection, `lane start`,
the change overlay, role rename, the lease operations, reacquire, takeover,
rebind, handoff export and import, retirement, the accepted release and the Git
effect admission call one `holder_gaps(lease, identity)`; `landing`, `merge` and
the proof issuer reach it through the current authority. It returns
`lease_holder_mismatch:<branch>` when the declared label is not the holder's
(replacing `lease_actor_mismatch`), `lease_binding_missing:<branch>` when the
Lease carries no binding, and `lease_binding_mismatch:<branch>` when the
binding names another session; a refusal carries every gap that applies, and
each handler passes them all on, not the first. A refusal that carried other
gaps beside its identity gaps keeps them, and the lane of its recovery comes
from the first gap that names a lane, not from a holder-ref contradiction. A
Lease in state valid or expired is decided by `holder_gaps`; a missing or
unknown one records no generation whose binding could be compared, so
`lease_identity_gaps` holds the caller to its declared self instead
(`self_identity_gaps`: the declared actor names the request's ref, and that ref
names no session other than the caller's own). One function names the
recovery for every surface that refuses: a label that names another holder is
that holder's handoff; a binding of another session is a takeover, which only
an accepted authorization admits; a missing binding is the rebind preview when
the Lease's label names the caller's own session, and a takeover otherwise,
because a rebind admits nobody else (D5). The lease operations, reacquire,
merge, the accepted release, the retirement recovery and the current authority
take their next step from it. A Lease that cannot be read names no step, so a
surface reporting a refusal keeps its own; the retirement recovery names the
lane's status for an identity gap that has no step, rather than the recovery it
refused. Where the platform's process table
cannot be read at all, a bound Lease is refused
(`lease_identity_unavailable:<branch>`) rather than decided on its label, so a
reader failure never weakens a binding. The MCP server's self-actor guard
(`surface/mcp/server.py`)
uses the same resolver so a long-lived MCP process does not re-admit a changed
caller. `lane start` decides the same gaps before its preview and before it
creates any ref, Lease or worktree. The handoff import's preview and its apply
decide the destination's existing Lease through one function, so an unknown
Lease, one held by another holder, or a state store that cannot be read refuses
the preview as it refuses the apply.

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

| Runtime  | Session marker                | A caller below it            |
| -------- | ----------------------------- | ---------------------------- |
| `claude` | `CLAUDE_CODE_HOST_SESSION_ID` | derived: that session        |
| `codex`  | none declared                 | declared: the walk ends here |

A runtime joins the table by naming its marker; until then it ends the walk,
because the next runtime above it is another session's. Where no table can be
read, a Lease that records a binding is refused (D3); a platform without a
reader mints no binding, so its own Leases keep the declared comparison.

Refusing those callers against a bound Lease was rejected: the proof issuer
(`mutation/proof.py`) and the landing admission run the same holder check, so
every detached proof and landing of a bound lane would be refused, and the only
alternative identity for them, a label, is what this Change stops trusting. The
extension, when a detached writer must be refused too, is a delegation the
derived holder records for one detached root process (its pid and start time,
for one lane and generation), read by `holder_identity` as that root's identity;
it joins at `holder_gaps` and `minted_binding` and changes no other caller.

### D7 — A store that refuses a Lease write is named by one code

Every Lease command that the state store cannot serve refuses with
`lease_store_unavailable:<branch>` and one diagnostic that keeps only the
store's sqlite condition name (`SQLITE_BUSY`, or the error class where sqlite
names none), because the store's own message may carry the database path. Only
`sqlite3.Error` takes this path; `lease/diagnostics.py` owns the code and the
diagnostic. The refusal is a `block`, since the store rolled the transaction
back. A store failure outside the Lease commands keeps its own handling and is
not this Change's to name. The capability was surveyed with `tool-survey`
before the module was written: no installed skill or CLI covers it.

## Risks / Trade-offs

- [The identity is the session, not the process] → admission compares the
  runtime and session id, so a session the application resumes after a restart
  keeps writing its lane; a new session is a new identity and needs a handoff
  or a takeover, and the refusal names it. The anchor's pid and start time are
  evidence in the binding and are re-checked only by the long-lived MCP
  process.
- [Reading an ancestor's environment could leak a secret into diagnostics] →
  the table read carries no environment; the environment is read only for the
  declared runtime ancestors the walk reaches, the resolver keeps the marker
  variable alone and never copies the environment into output, and evidence
  fields are the id, pid and start time only.
- [Every process below one session acts as that session] → subagents,
  background jobs and a `claude` CLI started from the session's shell inherit
  the marker the session's host set, unless their own host replaces it, so
  they write that session's lanes. The Change separates sessions from one
  another, not the workers inside one.
- [A harness upgrade renames its marker variable] → the marker set is one
  declared table with its reader. Until it is updated, that runtime's sessions
  are admitted on the declared basis (D6) and every decision reports
  `identity basis: declared`, so the lapse is visible rather than silent; a
  Lease they mint in that window is unbound.
- [Each derivation reads the whole process table] → about 0.050 s per call,
  the environment read of one runtime ancestor included (median of ten reads
  with 1,225 processes on this host, 2026-12-13); a command derives a few
  times, and the long-lived MCP process derives once and re-reads only its
  anchor.
- [A decision reads the lineage twice: once to admit, once to report its
  basis] → both reads walk the same process's ancestors, which change only
  when an ancestor exits and the process is re-parented. In that window the
  report can say `declared` for an admission that compared the binding; the
  admission itself is never weaker than either read, so the cost of one more
  0.050 s read was not paid to close it.
- [A process the platform hides is a missing entry] → on Linux with `/proc`
  mounted `hidepid=1` or `2`, another user's process (an `sshd` privilege
  parent, `cron`, `sudo`) is absent from the caller's table, so a caller whose
  chain passes one reads as unavailable and is refused against a bound Lease
  rather than admitted on its label. The failure is closed; a mount option
  this reader cannot see through is where a hidden-parent rule would join.
- [A reader that fails while a Lease is minted records it unbound] → the
  identity cannot tell a platform without a reader from a read that failed
  once, so a mint during a failed read writes no binding. The Lease is then
  decided on its label, as before this Change, until its holder rebinds it;
  telling the two apart is where a refusing mint would join.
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

The Change's own tests took the suite past the total-test ceiling of the
day. DR-0043 (`docs/decisions/dr-0043-test-budget-step-125.md`) records
what followed — the cut of this Change's own redundant tests and then the
ceiling's one step, to 125,000 line-equivalents — and the Change
`test-budget-step-125` carried that step.

## Open Questions

None that would change the specs or task order. The exact Windows mechanism,
if Windows writers are ever admitted, is a later change of its own.
