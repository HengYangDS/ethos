---
title: "One unreadable ref intent refuses an unrelated deletion, and one code names every cause"
state: "open"
since: "v0.2.0-alpha.5"
workaround: >-
  Retry the refused command when nothing else is writing refs in that repository; the same plan
  then passes unchanged. Before retrying, read `data.stderr` and `data.process_failure` from the
  refused result and keep them — they name the carrier. Where a result was already projected away,
  `git rev-parse --git-path ethos/ref-intent` names the shared directory, and
  `git for-each-ref refs/heads/work` shows which other lanes are being retired at that moment.
---

A Git ref transaction that a Work Lane retirement needs can fail with `git_effect_cas_rejected`
while the ref it deletes never moved, and the code names no cause. The same plan then passes on a
retry, so the refusal reads as transient without saying what it was.

`git_effect_cas_rejected` is the name for every nonzero exit of `git update-ref --stdin -z`
(`src/ethos/adapters/repo/git_effects.py:268`, the code at line 293). Three different causes
produce that exit with the same effect on the refs:

- The reference-transaction hook blocks the prepared transaction.
- Git cannot take `$GIT_DIR/packed-refs.lock`. Git then stops after `preparing` and `aborted` and
  never runs `prepared`, so no hook decides anything. A loose ref deletion takes that lock too.
- Git cannot take `refs/heads/<branch>.lock`, or a reflog lock, for the ref it deletes.

None of these can be told apart from the result alone: `required_gaps` carries the one code in
every case.

The second carrier that is specific to ETHOS is the ref-intent directory. It is one per repository
— `ref_intent_dir` resolves `ethos/ref-intent` through `git rev-parse --git-path`, so every Work
Lane of the repository shares it (`src/ethos/adapters/admission/ref_intent.py:67`). The hook's
`claim_ref_intent` runs `_select_intent` before it takes `_locked_intents` (`ref_intent.py:133`,
`173`, `113`), and `_select_intent` walks `sorted(directory.glob("*.json"))` and reads every file
(`ref_intent.py:184`). `_read` returns `None` for any `OSError` or `ValueError`
(`ref_intent.py:349`), so one file that disappears or is unreadable between the glob and the read
refuses the whole transaction with `ref_intent_payload_invalid` (`ref_intent.py:188`) — whoever owns
that file, and whichever ref the transaction touches. A caller's own intent is not the only one
that can be read: another lane that finishes its transaction in that window clears its file, and
the file it clears is one this transaction has already resolved but not yet read.

Reproduced on 2026-12-11 in throwaway Git repositories, not in a governed checkout:

- Hook exits 1 in `prepared`: exit 128, ref unchanged, `prepared` never reached.
- `packed-refs.lock` held: exit 128, ref unchanged, Git stops after `preparing` and `aborted`.
- `refs/heads/<branch>.lock` held: exit 128, ref unchanged.
- Another process's intent file deleted between the glob and the read: the claim returns
  `ref_intent_payload_invalid` with the caller's own intent intact.
- 175 rounds of plain Git concurrency — two `update-ref` transactions, an attestation ref write
  against a deletion, a real `git pack-refs --all` against a deletion, and a packed-ref deletion
  against a loose-ref deletion — produced no failure.

Observed once, from `dmgr`'s own Attestations on 2026-12-11. `agent:fbee0c` deleted fourteen
work-lane refs in that repository between 03:17:40 and 03:20:00, one about every ten seconds. A
lane retirement had removed its worktree and then failed its ref deletion with
`git_effect_cas_rejected` at 03:19:10, between that executor's 03:19:01 and 03:19:13 deletions;
`ethos lane retire recover` at 03:23:44 passed in seven seconds once the executor had stopped. The
run also recorded that the ref was still at the value the plan expected, and the Lease was valid
for the acting identity. The exact gap code was not kept: the refusal's `data` field held it, and
the operator's own `jq` projection dropped it before it was read.

Read at `dev` `b3c4e0260` and in `v0.2.0-beta.14` on 2026-12-11; the mechanism was reproduced, not
the incident's single cause. `v0.2.0-alpha.5` holds the same selection, which `0f8e50263` introduced.

A repair belongs to the two carriers and needs its own Change: take the intent lock before the
glob, skip a foreign file instead of refusing every transaction, and split the code so a held lock
and a refused hook no longer share one name.
