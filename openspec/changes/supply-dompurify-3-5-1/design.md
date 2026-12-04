# Design

## Context

See the [proposal](proposal.md). The finding was read on 2026-12-04 from the dependency evaluation
at the head of the `test-budget-step-120` lane (5e254d1), which reports
`unapproved_or_expired_findings` for `dompurify` 3.4.18, GHSA-hrxw-jjj6-2g2j, as the only
blocking subject; the bundled npm findings (tar, glob, minimatch) are reported, not blocking,
while npm 12.2.3 is its registry's latest. The lock's `dompurify` entry sits at
`node_modules/dompurify`, reached through `@allurereport/web-commons`'s `^3.4.17`; no override
names it today. 3.4.18 entered with `af29ab68b` (2026-11-18) and every release through beta.12
locks it.

The repository's dependency policy (`.config/checks/dependency-vulnerabilities/policy.toml`)
blocks findings that a stable release fixes and reports the ones that no official stable release
fixes. The dispositions there accept two specific bundled npm findings for the production-release
scope, and their rationale records that the owner chose on 2026-11-29 to carry those records to a
moved lock rather than remove them; each later lock move rebound `lock_sha256` (OpenSpec 2.2.0,
cross-spawn, tar).

## Goals / Non-Goals

Goals:

- The dependency audit passes at the new lock in the production-release scope, with the finding
  fixed rather than accepted.
- The accepted records keep their identity, scope, approval and expiry across the lock move.

Non-Goals:

- Removing `@allurereport/web-commons` or Allure's report tooling. The report tooling is the
  product's own npm surface and removing it is a separate decision.
- Any change to the bundled npm findings.

## Decisions

1. **Fix the lock rather than accept the finding.**
   - **Rests on:** the policy's rule that a fixable finding blocks; the owner's acceptance of
     2026-11-29 covered the bundled npm findings, which have no fixed npm release, not this one.
   - **Considered:** a new production-release disposition (it needs the owner's approval
     reference and standing policy says fix first); removing the report tooling (out of scope
     here).
   - **Chosen because:** 3.5.1 is the stable fix, in range, and already older than the release-age
     bound.
   - **Applies to:** the npm lock only.
2. **An exact override at 3.5.1 rather than a plain relock.**
   - **Rests on:** every existing override is an exact version; a range would let a later version
     enter on any relock without review.
   - **Considered:** updating the lock in place at latest-in-range, which leaves the next relock
     free to drift again.
   - **Chosen because:** the override is the repository's recorded form for a supply pin, and the
     next bump becomes its own reviewed commit, as with tar 8.0.4 and cross-spawn 7.1.2.
3. **Rebind the two dispositions to the moved lock.**
   - **Rests on:** the owner's 2026-11-29 choice to carry the records to a moved lock; the
     rationale's own account of successive rebindings.
   - **Considered:** leaving the records bound to the old hash, which would make the audit treat
     them as inapplicable and block on the bundled findings.
   - **Chosen because:** the records' identity, scope, approval and expiry do not change; only
     the lock they are read against does, and the rationale gains one line recording this move.

## Risks / Trade-offs

- The release subject moves from `6b5482cfe` to this Change's landing. Every release-day record
  (qualifications, copies-closed, the release audit) must be re-read at the new head before the
  00:05 tag, or the tag stops by its own conditions; unproved until they are re-read there.
- The relock needs the npm registry; an outage blocks both the lock move and the audit, and the
  tag then slips to the next slot, as the kit's own comment on a late finding provides.
- An exact override at 3.5.1 hides nothing: a later advisory against 3.5.x would be reported by
  the audit as this one was.
