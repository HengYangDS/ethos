# Design

## Context

This Change repeats the refresh that `2026-12-05-supply-latest-stable` performed, on the same
carriers and under the same authority: the owner's decision of 2026-11-29 that pinned third-party
sources move to the latest stable with the 24-hour release-age bound kept, and his request of
2026-12-08 that every governed repository's supply follow it. No new mechanism is introduced;
where an earlier refresh named a resolution step, this Change uses that step unchanged.

The bound that decides each target is rolling: the resolver's own time less 24 hours, read at
each resolution. An earlier dry run at 2026-12-06T21:57Z served only as an estimate; the
committed locks are the record of what the resolvers actually wrote.

## Goals / Non-Goals

**Goals**

- Every surface ETHOS pins by version — npm overrides and lock, `uv.lock`, Mise tools, the hosted
  CI's Mise pin and the Actions — at the newest release the 24-hour bound admits.
- Every pin that stays carries its lifting condition in the proposal, so the next refresh reads
  the same list.

**Non-Goals**

- Major upgrades that break a consumer: `cross-spawn` 8.0.0 stays held.
- A schedule that compares pins to their newest release: the `supply-currency-verb` Change owns
  that verb.
- The behavioural effect of the new Mise on the gates. If the bumped tool changes a gate's
  output, that is a defect of the tool or of the gate and is fixed there, not by holding the pin.

## Decisions

1. **Resolve both locks with their own tool, not by editing entries.** `npm update
   --package-lock-only` with `--before=<cutoff>` and `uv lock --upgrade` under the lock's
   `exclude-newer`. The resolver is the only writer; a hand-edited lock cannot be trusted to
   satisfy its integrity fields.
2. **Give npm the tarball it needs.** The ledger carries `npm` 12.2.3 as a dependency, and npm 12
   defaults `allow-remote = "none"`, so the resolver refuses the package tarball
   (`EALLOWREMOTE`). The refresh passes `--allow-remote=all` for this run only; the repository
   does not adopt that default elsewhere.
3. **Measure `uv.lock` in a real Git worktree.** ETHOS's own `source_build_identity` needs `.git`,
   and a trimmed or exported copy fails with `package_build_identity_missing`. The lane itself is
   the honest place to resolve it.
4. **Pin Actions by commit SHA.** The repository already pins by SHA; the move rewrites the SHA
   and keeps the version comment.
5. **Hold the two under-bound patches and the one breaking major**, each with its condition in
   the proposal; the refresh does not reach past the bound to shorten the next cycle.

## Risks / Trade-offs

- The hosted CI's Mise moves 2026.11.14 → 2026.12.4, and the gates that run there then run under
  the newer tool. The local proof uses the Mise this host has; the hosted run is the evidence for
  the bumped pin, so the Change lands only after both hosted planes are read at its head.
- The npm lock's move set includes two removals. The lock diff is read entry by entry before the
  commit; an unexplained removal is a refused change, not a ship.
- A moved transitive package can change a gate's behavior (for example a lint rule's default).
  The full proof at the committed head is the acceptance, and a gate that fails there is
  diagnosed at its owner.

## Migration Plan

The Change is the migration: one lane, one commit set, the full proof at the head, then the
normal landing. Rollback is the revert of that commit set; no stored state, contract or schema
changes.
