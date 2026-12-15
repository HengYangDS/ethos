# Answer the lane's model-review findings

## Why

The model review of the lane's whole diff reported fourteen findings. Two are false: `except
OSError, subprocess.SubprocessError:` is PEP 758 syntax, valid on the runtime's Python 3.14. The
others name real weaknesses the lane already carries — a binding write that can leave a lane
unbound, a refusal that drops one of its own gaps, an unreadable identity that reaches the command
boundary as a raw message, and tests that no longer pin what their docstrings claim. Later review
rounds and an independent reader found more of the same kind: a failure report that dropped the
verdict its error carried, a compensation whose own store error replaced the original failure,
and two surfaces that classified a refusal differently. The lane cannot land with those findings
unanswered.

## What Changes

- `record_binding` refuses, instead of returning an empty binding, when a mint that carries a
  binding names no stored Lease row; the caller's transaction rolls back.
- `CurrentAuthority.gaps` carries every gap the Lease check found, not only its identity subset.
- A `minted_binding` failure during reacquire maps to the registered `lease_identity_unavailable:`
  gap and its bounded diagnostic, as every other Lease command does.
- `archive_preflight_report` requires the root and actor its identity steps read, so no caller
  reaches `identity_step` without them.
- The retirement's identity step keeps a Lease refusal it meets (`OutcomeError`) in its report,
  with the verdict `lease_verdict` gives the named gaps, instead of letting it escape.
- A lane start's failure report classifies its error the way the archive does: an `OSError` is a
  refusal named by its errno under `lane_start_failed`, another error is one only when its
  message opens with a registered code, and anything else is a defect that is compensated,
  noted with any residue, and re-raised.
- The report keeps the verdict its error declares: an effect whose outcome cannot be confirmed
  reads `unknown`, from a Lease commit or a Git process alike (`error_verdict`), and a handoff
  import that wraps such an error passes the same verdict on.
- Compensation never replaces the failure it compensates: a worktree, Lease or ref cleanup that
  fails becomes its own gap, and the failure report's Lease read names an unreadable store
  unknown.
- Tests pin the injected keys, the expired-lease rows' absence for a foreign lease, and the
  recognition of a caller's session whose pid changed; the expiry projection test uses one shared
  expiry helper instead of writing both storage rows by hand. Further tests pin the errno naming
  without a path, a prose `ValueError` as a defect, an unconfirmed Git effect, a compensation
  store failure, an unreadable store, a defect's compensation note, and the handoff import's
  unconfirmed commit.
- One `state_transaction` opens every state-database write transaction under the declared
  `timeout.lock_seconds` wait, so a busy store refuses after one deadline instead of SQLite's
  five-second default at each call site.
- A handoff import's compensation removes its Git carriers outside the write lock and takes the
  lock only for the Lease read and the revoke, so a long `git worktree remove` cannot make
  another command's Lease write time out.
- A lane start whose Lease write meets an unavailable store reports the registered
  `lane_start_state_unavailable` gap, and the hook protocol turns a store or process failure into
  a coded refusal, instead of either reaching the command boundary as a traceback.
- The pre-commit size check reads every staged blob through one `git cat-file --batch` process
  instead of one `git show` per staged file.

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
`src/ethos/adapters/mutation/lane_lifecycle/archive/refusal.py`,
`src/ethos/adapters/mutation/lane_lifecycle/start.py`,
`src/ethos/adapters/mutation/lane_lifecycle/start_compensate.py`,
`src/ethos/adapters/mutation/lane_lifecycle/handoff/destination_import.py`,
`src/ethos/adapters/mutation/lane_lifecycle/handoff/destination_cleanup.py`,
`src/ethos/adapters/mutation/lane_lifecycle/handoff/package.py`,
`src/ethos/adapters/mutation/lane_lifecycle/handoff/transfer.py`,
`src/ethos/adapters/mutation/lane_retirement/operation.py`,
`src/ethos/adapters/repo/hook/activation.py`,
`src/ethos/adapters/repo/hook/protocol.py`,
`src/ethos/adapters/repo/hook/staged_size.py`,
`src/ethos/adapters/repo/hook/staged_text.py`,
`src/ethos/adapters/store/state/schema.py`,
`src/ethos/adapters/store/state/lease/projection.py`,
`src/ethos/adapters/store/state/lease/lifecycle/transitions.py`,
`src/ethos/adapters/store/state/lease/lifecycle/effects.py`,
`src/ethos/contracts/outcome.py`, `src/ethos/contracts/codes/gaps.toml`, and the tests that read
them, including `tests/unit/lanes/test_lane_start.py`,
`tests/unit/lanes/handoff/test_transfer_failure_surfaces.py`,
`tests/unit/adapters/repo/hook/test_staged_size.py` and
`tests/support/lifecycle_cases.py`. Two new gap codes (`lane_start_failed`,
`lane_start_state_unavailable`); no wire change and no schema change.
