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

## Risks / Trade-offs

- [The new refusal could reject a legitimate mint] → every caller writes the row first in the same
  transaction; each path has a test, and the store tests exercise them.
- [The extra dataclass field changes equality or construction] → the field defaults to `()` and is
  set only by `resolve_current_authority`; tests build the authority through that resolver.
- [Requiring root and actor breaks a caller] → the three production callers pass both today; the
  two test calls are updated in the same commit.

## Migration Plan

None: no schema, no wire and no configuration change. The refusal is reachable only from a
mistaken caller.

## Open Questions

None.
