# Answer the lane's model-review findings

## Why

The model review of the lane's whole diff reported fourteen findings. Two are false: `except
OSError, subprocess.SubprocessError:` is PEP 758 syntax, valid on the runtime's Python 3.14. The
others name real weaknesses the lane already carries — a binding write that can leave a lane
unbound, a refusal that drops one of its own gaps, an unreadable identity that reaches the command
boundary as a raw message, and tests that no longer pin what their docstrings claim. The lane
cannot land with those findings unanswered.

## What Changes

- `record_binding` refuses, instead of returning an empty binding, when a mint that carries a
  binding names no stored Lease row; the caller's transaction rolls back.
- `CurrentAuthority.gaps` carries every gap the Lease check found, not only its identity subset.
- A `minted_binding` failure during reacquire maps to the registered `lease_identity_unavailable:`
  gap and its bounded diagnostic, as every other Lease command does.
- `archive_preflight_report` requires the root and actor its identity steps read, so no caller
  reaches `identity_step` without them.
- The retirement's identity step normalises an unreadable Lease to an empty mapping.
- Tests pin the injected keys, the expired-lease rows' absence for a foreign lease, and the
  recognition of a caller's session whose pid changed; the expiry projection test uses one shared
  expiry helper instead of writing both storage rows by hand.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes. The fixes keep the behaviour the accepted capabilities state.

## Impact

`src/ethos/adapters/mutation/lane_retirement/linked.py`,
`src/ethos/adapters/admission/current/authority.py`,
`src/ethos/adapters/mutation/lane_lifecycle/lease/acquisition.py`,
`src/ethos/adapters/mutation/lane_lifecycle/archive/command.py`,
`src/ethos/adapters/store/state/lease/lifecycle/transitions.py`, and the tests that read them. No
wire change, no new gap code, no schema change.
