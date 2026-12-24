# Design: continue the 0.3.0-beta.1 release after the candidate advanced

## Context

The release Change `beta-1-0-3-0-release` was archived at `5de3f71d4` on accepted dev
`1a72e6303`. The lane's proposal ref on GitHub is at `5de3f71d4`. Then `candidate/dev` advanced
to `403dbbd9a`: 22 new commits, four archived Changes (`forge-command`,
`patch-added-references`, `refusals-name-their-cause`, `repair-plan-counts`) and their entries in
`[Unreleased]`. `v0.2.0..403dbbd9a` is 76 commits with thirteen Changes archived since the tag:
`budget-recheck-0-2-0`, `format-gates-cost`, `hosted-unacquired-jobs`, `proof-reuse-existing`,
`rebuild-message-items`, `refusals-name-their-repair`, `retire-one-time-migrations`,
`returned-records-report`, `review-remaining-defects`, `forge-command`, `patch-added-references`,
`refusals-name-their-cause` and `repair-plan-counts`. `defects/` holds 104 entries at the base,
one of them closed; the lane deletes the one open entry this release repairs, leaving 103.

## Goals / Non-Goals

**Goals:**

- A lane head that contains `5de3f71d4` and `403dbbd9a` as ancestors, so the GitHub proposal ref
  advances by fast-forward and `candidate/dev` lands by fast-forward.
- A `0.3.0-beta.1` entry that covers every archived Change since `v0.2.0` and names the current
  upgrade-from read.

**Non-Goals:**

- Rewriting the archived release Change, its hashes or its counts; it stays as historical
  evidence.
- Changing `VERSION`, `[release.upgrade_from]`, `defects/`, or any product code, gate or
  specification.

## Decisions

1. **An ordinary merge preserves both histories.** `ethos lane refresh-base --strategy merge`
   merges `candidate/dev` into `5de3f71d4`; no rebase, reset or force update.
2. **The archive stays unchanged.** The continuation Change records the refreshed census; the
   archived release Change is not edited.
3. **The `CHANGELOG.md` conflict is resolved by keeping the new entries in the
   `0.3.0-beta.1` section.** Those lines came from `candidate/dev` unchanged.
4. **The upgrade-from line names the current read.** `ethos lane upgrade-from --json` at the
   merged head reads 17 subjects pinning 0.2.0, because a seventeenth consumer record appeared
   on the releasing host at 10:36.

## Risks / Trade-offs

- If `candidate/dev` advances again before the proof, this continuation merges again; no rebase.

## Migration Plan

None.
