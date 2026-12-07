# Design: git-read-cache-per-invocation

## Context

See [proposal.md](proposal.md) — Why.

The adapter already shares immutable-object reads: `src/ethos/adapters/repo/invocation_facts.py`
keeps, for one invocation, the first successful result of `cat-file`, `ls-tree`, `merge-base`,
`rev-parse` and `show` when every operand is a full object ID (or `object:path`), and
`run_git` consults it before starting a process. Refs, abbreviated names, the index, the
worktree and configuration-dependent output stay fresh by design, and failures are never
reused.

Measured on 2026-12-07 at `77c19792` by counting every `run_git` argument tuple of
`tests/unit/cli/land/test_identity.py::test_identity_transition_is_explicit_and_target_scoped[accepted-sync-loss]`
(the case that spends 55 to 80 s in the gate): 3,111 Git commands of 211 distinct argument
tuples, 3,021 commands belonging to a repeated tuple. The repeated tuples the current reuse
does not serve are mutable reads: `rev-parse --git-common-dir` 536, `branch --show-current`
106, `rev-parse HEAD` 101, `worktree list --porcelain -z` 81, `for-each-ref
--format=… refs/ethos/attestations-set` 78, `rev-parse --verify candidate/dev` 59,
`check-attr -z --stdin --source <sha>` 51. Each child process costs about 24 ms.

## Goals / Non-Goals

Goals:

- Serve a repeated declared read within one invocation without a second process, until an
  effect runs.
- Keep the observable results of an invocation unchanged: nothing survives it, and an effect
  ends the sharing.
- Record a measured before and after value for the same case and for the gate.

Non-Goals:

- No cross-invocation sharing; a new invocation observes the repository anew.
- No batching redesign of `cat-file --batch` or other multi-object reads; that is a separate
  optimization with its own risk.
- No change to which failures are reused (none are).

## Decisions

**D1. Extend the existing module rather than add a second cache.** `invocation_facts.py` already
owns the invocation scope, the lock, the byte budget and the "failures never reused" rule;
mutable reads join it through the same `reuse_key`/`reused`/`retain` path, keyed with a
generation. Alternative: a second cache in `git.py`; rejected because two owners of one
invocation's visibility would drift.

**D2. A generation ends the sharing, not a command list on the reuse side.** Every `run_git`
call that the adapter cannot classify as an observation increments the generation before it
runs; declared read keys carry the generation, so all earlier shared reads become unreachable at
once. A read that is not shareable (`status`, `diff`, `ls-files`, `cat-file`, `grep`, `log`, …)
is still an observation and does not end the sharing, because it can only read; the first
version bumped on it too, and the measurement showed the sharing then almost never hit.
Unclassified verbs count as effects, so a verb missing from the read list costs one sharing
opportunity and never a stale answer. Alternative: invalidate specific keys per command (e.g.
ref changes evict `rev-parse HEAD`); rejected because the relation between a command and every
read it can change is exactly what would go wrong.

**D3. Declare only the reads the measurement shows, and declare them by argv shape.**
`rev-parse --git-common-dir` (a repository constant), `rev-parse HEAD`, `rev-parse --verify
<ref>`, `branch --show-current`, `worktree list --porcelain -z`, `for-each-ref` over
`refs/ethos/attestations-set`, and `check-attr --source <object>` (immutable). Alternative:
share every read without stdin; rejected because working-tree and index reads (`status`,
`diff`, `ls-files`) change without any Git command ETHOS runs, so no generation can bind them.

**D4. `--git-common-dir` is an invocation fact, not a generation-keyed read.** It is fixed for a
repository once its layout exists, and a layout change is an effect; it is also the single
largest repeat (536 calls). It joins `invocation_fact`, keyed by the resolved root and the
configuration overlay.

**D5. The byte budget and copy semantics stay.** Reused results are private copies, the
64 MiB retained-output budget still bounds memory, and a read whose output would exceed the
budget simply is not retained.

**D6. One switch for the whole behavior, off by an environment variable, for the measurement.**
`ETHOS_GIT_SHARE_READS=0` restores per-call execution, so the before and after readings are the
same tree and the same test. It is declared in `system/surfaces.toml` as a runtime input, because
the product reads it, and documented nowhere else: it is a diagnostic switch, not a supported
option.

## Risks / Trade-offs

- [A ref changes by another writer between two identical reads in one invocation] → the second
  read answers the earlier value. ETHOS already assumes one executor per local repository
  (`repository-transaction`: "One executor owns each local repository ref effect"), and every
  command ETHOS runs itself bumps the generation. Residual exposure is a foreign writer inside a
  single invocation, which no gate depends on.
- [A declared read is wrong about what it depends on] → a stale observation reaches a product
  decision. Mitigation: the declared list is small, each entry is covered by a test that changes
  the repository through an effect and asserts a fresh observation, and the effect generation
  covers every undeclared command.
- [The switch hides a regression when left off] → the measurement protocol reads `0` explicitly
  and the default is on; a test asserts the default.
- [Memory] → the retained budget is unchanged, and mutable reads are small.

## Migration Plan

- Lands on `candidate/dev`; reaches users in the release after `0.2.0-beta.14`.
- Rollback: revert the Change; no data or record format changes.

## Open Questions

None.
