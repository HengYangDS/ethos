# Tasks

## 1. Result word and continuation

- [x] 1.1 Name the request's own condition — a tag is named, or the release ref does not already
      equal accepted — once in `promote_release`, and read it at the request lock, at the effect
      gate and at the final result. Done when the expression appears once in the module.
- [x] 1.2 Report `unchanged` with no next action for a selection that names no change, in the
      preview and the apply alike, and keep `ready_to_release` and `released` for a selection that
      names one. Done when the accepted scenario's three result clauses pass.
- [x] 1.3 Read the observed release ref: a tagless selection whose ref already names the requested
      object reports `unchanged` and applies nothing, even when a stored plan exists. Done when a
      repeat of a released request reports `unchanged`, writes no attestation and leaves every ref
      where it was.
- [x] 1.4 Hold the request's condition once, as `_Selection.changes_ref` and `reserves_update`, and
      read those at the lock, the effect, the evidence guard and the result. Done when neither
      `effect` nor `promote_release` restates it; the mirror precondition in `_observe` stays a
      separate fact.

## 2. Proof

- [x] 2.1 Add one regression that runs `accepted_ff` with `previous == head` and no `--tag`, in the
      preview and the apply, and asserts `unchanged` with no continuation, no ref move and no new
      effect Attestation. Done when it fails on the base and passes with 1.1 and 1.2.
- [x] 2.2 Record the known defect in `defects/release-unchanged-reports-released.md` with
      `state = "open"`, its `since` release and its workaround. No gate reads `defects/`, so the
      completion is that the entry is tracked and Prettier accepts it.
- [ ] 2.3 Pass the focused release tests, the OpenSpec validation and the repository gates at the
      committed head. Done when each passes. At 03a397f48 the release tests pass whole (45)
      and OpenSpec passes (66 items); the gate set runs with the landing after the beta.13 tag.

## Workflow follow-up

- The fix enters the release after 0.2.0-beta.13. The entry's `fixed_in` stays empty until that
  release exists; the Change that lands it names that release when it is known.
