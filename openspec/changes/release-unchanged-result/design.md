# Design

## Context

See the [proposal](proposal.md). The result block is `promote_release`'s final return in
`src/ethos/adapters/mutation/accepted/release.py`; it has read `"state": "released" if apply else
"ready_to_release"` unchanged since 2026-09-17 (`d57837614`, first shipped in v0.2.0-alpha.5).

Three facts decide the shape of the fix:

- The effect gate was `apply and (tag or previous != head)`, and the request lock used the same
  expression. `previous != head` in `accepted_ff` is exactly what
  `release_mirror_requires_accepted_closeout` in `_observe` also allows to pass: it requires
  `previous == head == ref_head(ref)`, so an aligned mirror is always `previous == head`. A
  selection that moves the ref belongs to `independent`, or to `accepted_ff` with a tag.
- `_Selection.effect()` reserves a ref update only when the ref moves and makes an aligned ref an
  assertion. The effect, the lock and the word read one condition, so `_Selection` names it once:
  `changes_ref` for the ref itself and `reserves_update` (`changes_ref or tag`) for anything that
  takes an effect.
- `src/ethos/contracts/verdict.py` refuses a `pass` that carries `required_gaps`. The correction
  must therefore be a state word, not a gap: a gap would turn the result into a block and would
  contradict the accepted scenario, which requires validation to succeed.

## Goals / Non-Goals

Goals:

- A reader can tell a validation from a release by the result alone.
- One predicate decides it, and no second copy of the condition appears.

Non-Goals:

- Deriving a tag from `VERSION` for an aligned tagless selection. The owner declined it on
  2026-12-04: it would turn every aligned fleet release into a tagged release, which is a version
  policy, not this repair.
- Changing what the effect does. The accepted scenario fixes the transition as it is.

## Decisions

1. **Name the predicate once, at the request's reads, and let the result read it.**
   - **Rests on:** the same condition decided the lock, the effect gate and the word; one
     property, `_Selection.reserves_update`, now answers all three, and `effect()` and
     `promote_release` read it and its ref half instead of restating either.
   - **Considered:** reading the effect's `updates` after `_execute` and reporting `unchanged` when
     it is empty. Rejected: the apply and the preview must agree, and the preview has no effect to
     read; a second derivation would let the two paths drift.
   - **Cost:** one local name and three reads of it, in place of three spellings.
2. **The word is `unchanged`, shared with the other owner that already reports it.**
   - **Rests on:** `src/ethos/application/land/release_acceptance.py` reports `state="unchanged"`
     when the requested object is already held — the same meaning in the same product surface.
   - **Considered:** `already_released`, `no_change`, `aligned`. Rejected: each names a fact the
     product does not check (it does not read that a release happened), or adds a second word for
     one meaning.
3. **Read the observed release ref for the word.**
   - **Rests on:** the word is about the world, not only the request. A repeat of a released
     request, with its `--release-head` now stale, replayed the stored plan, failed its
     compare-and-swap and reported an unknown partial transition. `_observe` already reads
     `ref_head`, so a tagless selection whose release ref names the requested object has its
     effect held: the result reports `unchanged`, applies nothing and shows no transition plan.
   - **Considered:** reporting `released` for the repeat, as the request's coordinates imply.
     Rejected: this invocation wrote nothing, and the wording would claim an effect it did not
     perform.
4. **The continuation is empty for both, as it already is for an applied release.**
   - **Rests on:** `EthosResult.continuation` is `done` when `next_action` is empty.
   - **Effect:** a reader of `unchanged` reads `next.kind: done` with `why: unchanged`. That is
     honest for a selection with nothing to apply. A consumer that acts on `why` must read the
     state, not assume a release.

## Risks / Trade-offs

- **A caller keyed on `released`.** One test asserts the word
  (`tests/unit/lanes/test_pre_adoption_legacy_refs.py`), and it names a tag, so it keeps it. No
  product code reads the word. Not exhaustive: a governed repository's own script may read it.
  Mitigated by the defect entry, which names the word change and the workaround.
- **`unchanged` on an apply that did write something.** Cannot arise: the same predicate gates the
  effect, so an apply that reports `unchanged` did not enter `_execute`.

## Migration Plan

None: no stored object, no schema and no caller contract changes. The word is read from the result
at the moment it is returned.
