# Design: answering the lane's model-review findings

## Context

See proposal.md — Why. The review record is `proof/review-be26a4e64-9ca3b44c9.json`; its fourteen
comments sit in the raw record. The lane's code was written and reviewed before this record, and
the repository runs Python 3.14, whose PEP 758 makes `except A, B:` valid without parentheses; the
record's two critical findings are that syntax read as a Python 2 leftover.

## Goals / Non-Goals

- Goal: close every finding that names a real defect without changing the public gap vocabulary or
  the storage schema.
- Goal: leave a written verdict for each finding, in the record's triage.
- Non-Goal: re-reading or rewriting the archived Change's design; the findings are answered here.
- Non-Goal: new gap codes, a new projection, or a rewrite of the lane's end-to-end tests.

## Decisions

1. **A mint that names no stored generation refuses.** `record_binding` drops the lane's row, then
   inserts the new one; when the mint carries a binding but no stored `leases` row matches its
   coordinates, it now raises `lease_generation_stale:<lane_ref>` so the caller's transaction rolls
   back. All five callers write the Lease row first inside the same transaction, so the refusal is
   a guard against a future caller's mistake, not a behaviour change for any present path. The
   alternative — returning an empty binding, as before — writes an unbound successor of a bound
   generation and enforces the label alone.
2. **The authority carries every gap.** `CurrentAuthority` gains `all_gaps`; its `gaps` property
   returns that tuple, and `identity_gaps` stays the identity-only subset the step reads. Before,
   `gaps` returned `identity_gaps or (reason,)`, so a Lease that named another holder and carried
   generation 0 published only the holder gap. The alternative — filtering a second time in
   `resolution.py` — keeps the loss in the carrier.
3. **An unreadable identity keeps its registered refusal.** `reacquire_lease` builds its minted
   binding inside the command's broad `try`; a `minted_binding` failure now raises
   `lease_identity_unavailable:<branch>` and records `identity_unreadable_diagnostic(error)`, as
   `rebind.py` and `operation.py` already do. The alternative leaves the raw exception text as the
   gap and names a step that repeats the failing command.
4. **An identity step gets its coordinates from the caller.** `archive_preflight_report` requires
   `root` and `actor` as keyword arguments without defaults. The three production callers already
   pass both; the two test calls are updated. The alternative — keeping the empty defaults — lets
   an identity gap produce a step that cannot work and hides it behind `lane status`.
5. **An unreadable Lease normalises to an empty mapping.** The retirement's identity step casts
   `authority["lease"]`; it now keeps the `isinstance` guard its sibling already uses, so a
   non-mapping value yields the refusal's own step instead of an `AttributeError` at the boundary.
6. **Three findings are answered as designed, not in code**, and the triage records why:
   - The retirement collapses a foreign lane into `foreign_work_lane_retire_authority_required`;
     the handoff is the step, and subordinate binding gaps cannot change it.
   - `LaneLease.from_payload` accepts the four-key payload because `to_payload` omits an absent
     binding; the key set stays exact — four or five keys, nothing else — so the wire stays strict.
   - `test_operation.py` is a wiring test beside the end-to-end sibling that drives the public
     preflight through a real repository.
7. **One owner opens the state store's write transaction.** `schema.state_transaction` sets the
   declared lock wait, `pragma foreign_keys`, an optional WAL mode, `begin immediate`, the
   commit and a rollback in `finally`; fourteen sites in eight modules call it, and
   `grep "begin immediate" src` finds only the helper. Before, only `exit.py` passed
   `seconds("lock")`, so every other site waited SQLite's five-second default, not the declared
   ten, and a copy of the preamble could drift from the rest. The alternative — the preamble
   repeated per module — is the drift the repository-wide audit found.
8. **A failed import removes its carriers between two short lease transactions.**
   `destination_cleanup` ran the Lease check, the carrier removal and the revocation inside one
   transaction, so a git subprocess ran while the write lock was held. The check now stands
   alone, the removal runs with no lock held, and a second transaction checks the Lease again
   and revokes it; a Lease that moved in between refuses with
   `handoff_import_compensation_failed` instead of revoking a successor's row. The alternative —
   holding the lock across the subprocess — blocks every other writer for the length of a
   process spawn.
9. **A store refusal during `lane start` names a code.** The start's catch now includes
   `sqlite3.Error`, which is a refusal, not a defect: the report carries
   `lane_start_state_unavailable` and the store's own condition as a `store_unavailable`
   diagnostic, and the compensation still runs. Before, a busy store escaped as a traceback with
   the started ref left behind. The alternative — publishing the raw `OperationalError` text as
   the gap — gives the caller no registered step to run.
10. **The hook's protocol layer keeps store and process failures inside its own refusal.** The
    admission's catch gains `sqlite3.Error` and `subprocess.SubprocessError`, so a busy store or
    a failed git read blocks the commit with `blocked_report`'s message and code instead of a
    traceback. The alternative — widening only the entrypoint's catch — misses the paths the
    admission raises from.
11. **The staged size check reads every blob in one git process.** `staged_regular_entries`
    returns each staged path with its index blob id, and `index_blob_contents` fetches them all
    through one `git cat-file --batch`; `check_staged_sizes` and `check_staged_text` both use
    the pair, so a commit's checks cost one process where every staged file used to cost a
    `git show`. The alternative — a `git show` per path — grows with the commit.

## Risks / Trade-offs

- [The new refusal could reject a legitimate mint] → every caller writes the row first in the same
  transaction; each path has a test, and the store tests exercise them.
- [The extra dataclass field changes equality or construction] → the field defaults to `()` and is
  set only by `resolve_current_authority`; tests build the authority through that resolver.
- [Requiring root and actor breaks a caller] → the three production callers pass both today; the
  two test calls are updated in the same commit.
- [Transactions now wait the declared ten seconds instead of SQLite's five-second default] → a
  writer that stalls holds others longer; the value stays the owner's declaration, and the
  contract test pins the wait to `seconds("lock")`.
- [The second Lease check can refuse a compensation the single transaction used to run] → the
  refusal names the moved Lease and the repair rerun handles it; the failure test drives both
  transactions with a spy.

## Migration Plan

None: no schema, no wire and no configuration change. The refusal is reachable only from a
mistaken caller.

## Open Questions

None.
