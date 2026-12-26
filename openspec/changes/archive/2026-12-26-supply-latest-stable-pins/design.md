# Design

## Context

See the [proposal](proposal.md). The pinned supply is declared in `.config/mise/config.toml`
(8 exact tools) and `.config/ci/verification.cue` (the `jdx/mise-action` commit). The lock
`.config/mise/mise.lock` records per-platform URLs and digests for those tools. The previous
refresh, `2026-12-08-supply-latest-stable-refresh`, moved the same carriers with the resolver as
the only writer.

## Goals / Non-Goals

Goals:

- The 9 pins at the latest stable release admitted by the 24-hour bound.
- The lock written by the resolver and every pin that stays explained.

Non-Goals:

- npm overrides, `uv.lock` packages and `package-lock.json` entries that are not a consequence
  of a moved pin; those belong to the npm and uv refresh.
- Holding a pin because the bumped tool changes a gate's output.

## Decisions

1. **The resolver writes the lock.** Regenerate `.config/mise/mise.lock` with Mise's own lock
   step at the new pins; a hand-edited lock cannot be trusted for its digests.
2. **Pin Actions by commit.** The repository pins `uses:` by SHA; the move rewrites the SHA and
   keeps the version comment where one is present.
3. **Split on a new gap.** If uv 0.14.0's lock format or node 26.15.1's bundled npm introduces a
   new gap (for example a moved `uv.lock` or `package-lock.json` entry), that pin leaves this
   Change into its own Change and the other 8 stay (统筹规划, 2026-12-26).
4. **The full proof is the acceptance** of any gate output that the bumped tools change.
5. **The uv floor, its lock and a moved error code follow their owners.** The two `uv>=` floors in
   `pyproject.toml` rise to 0.14.0 and `uv.lock` follows by `uv lock --upgrade-package uv` (only
   the uv package moves). Vale 3.33.1 moved a malformed vocabulary regexp's error code from E100
   to E200 (its release notes name the move), so the two assertions in
   `tests/unit/adapters/gates/test_configuration.py` name E200.

## Risks / Trade-offs

- uv 0.14.0 may rewrite `uv.lock` or refuse the existing lock → measured by the precheck and
  split per decision 3.
- Node 26.15.1's bundled npm may move `package-lock.json` → same split.
- A moved tool can change a lint rule's default → the full proof diagnoses it at its owner.

## Migration Plan

One lane, the pins and the lock, a full precheck and proof at the head, then landing. Rollback
is the revert of the commit; no state or schema changes.

## Open Questions

None.
