# Design

## Context

See proposal.md - Why. Four facts of the source and one reproduction decide the entry's text.

- `_apply_git_ref_transaction` raises `git_effect_cas_rejected` for any nonzero exit of
  `git update-ref --stdin -z`, with `reason="native_exit_nonzero"`
  (`src/ethos/adapters/repo/git_effects.py:268`, the code at line 293). The code names the
  enforcement boundary, not the cause.
- The reference-transaction hook blocks a prepared work-lane deletion through
  `work_lane_ref_transition_report` (`src/ethos/adapters/admission/transitions.py:19`), whose
  `claim_ref_intent` call runs `_select_intent` before `_locked_intents` is taken
  (`ref_intent.py:133`, `173`, `113`). `_select_intent` walks `sorted(directory.glob("*.json"))`,
  and `_read` returns `None` for any `OSError` or `ValueError` (`ref_intent.py:349`), so a file
  that disappears or is unreadable between the glob and the read refuses the whole transaction
  with `ref_intent_payload_invalid` (`ref_intent.py:188`), whoever owns that file and whichever
  ref the transaction touches.
- The directory is one per repository: `ref_intent_dir` resolves `ethos/ref-intent` through
  `git rev-parse --git-path`, so every Work Lane of the repository shares it (`ref_intent.py:67`).

Reproduced on 2026-12-11 in throwaway repositories, not in any governed checkout:

- `git update-ref --stdin -z` exits 128 and leaves the ref unchanged for three different causes: a
  hook that exits 1 in `prepared`; a held `packed-refs.lock`, where Git stops after `preparing`
  and `aborted` and never runs `prepared`; and a held `refs/heads/<branch>.lock`.
- Deleting another process's intent file between the glob and the read returns
  `ref_intent_payload_invalid` while the caller's own intent stays intact.
- 175 rounds of plain Git concurrency — two `update-ref` transactions, an attestation ref write
  against a deletion, a real `git pack-refs --all` against a deletion, and a packed-ref deletion
  against a loose-ref deletion — produced no failure, so a Git-level lock held for the width of a
  normal transaction is unlikely to be what happened.

The observed incident, from the repository's own Attestations: `agent:fbee0c` deleted fourteen
work-lane refs in `dmgr` between 03:17:40 and 03:20:00, one about every ten seconds; the failing
deletion at 03:19:10 sits between its 03:19:01 and 03:19:13 deletions, and `ethos lane retire
recover` at 03:23:44 passed in seven seconds once that executor had stopped.

## Goals / Non-Goals

**Goals:**

- The entry names what a person sees, the causes that share that shape, what was reproduced, and
  what to do meanwhile, in the form and fields every other entry uses.

**Non-Goals:**

- Naming the repair's shape — taking the lock before the glob, skipping a foreign file instead of
  refusing, or splitting the code — which is the repairing Change's decision.
- Assigning the incident a single cause. The exact gap code was not kept: the report's `data`
  field held it and the operator's own `jq` projection dropped it.

## Decisions

**One entry, no product change.** The entry is the carrier the owner chose on 2026-11-19 for known
defects; a repair is separate work.

**The entry states the mechanism, not a verdict about the incident.** The reproduction establishes
that each carrier can produce the shape; it does not establish which one did. Writing "the hook
refused" would overstate it, and writing "concurrent git locking" would contradict the 175 rounds.

**`since` is `v0.2.0-alpha.5`.** `0f8e50263` (2026-08-02) introduced `ref_intent_payload_invalid`
in `_select_intent`, and `git tag --contains 0f8e50263` begins at `v0.2.0-alpha.5`.

## Risks / Trade-offs

- The entry says a shared directory can refuse an unrelated transaction. If a later Change splits
  the code or narrows the refusal, the entry's `state` moves to `resolved` through the form
  `resolved-defects-leave` set; nothing reads the entry today.
