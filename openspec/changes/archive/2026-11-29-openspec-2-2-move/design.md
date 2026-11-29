# Design

## Context

ETHOS embeds the OpenSpec CLI as an npm dependency and loads twelve of its internal modules through
`src/ethos/adapters/openspec/configuration.mjs`. Under 2.2.0 those modules export 21 of the 22 names
the bridge loads; the missing one is `readKeptSharedSkills`, which 2.1 removed with the record's
`keep` lines. A prototype on a scratch clone of `dev` (2026-11-29) applied the move and ran the
OpenSpec, archive, assistant and committed-record tests; every failure traced to one of the three
changes below. The same 14 governed checkouts on this host gave identical `ethos status`, proof
preview and deep OpenSpec report under both builds.

## Goals / Non-Goals

**Goals:**

- ETHOS judges with the OpenSpec release its authors use.
- The bridge reads OpenSpec's record as 2.2.0 writes it.

**Non-Goals:**

- Using any 2.2.0 capability beyond what 2.0.0 offered; the plan of 2026-11-29 for native OpenSpec
  use places those in later Changes.
- Moving a governed repository's own OpenSpec pin.

## Decisions

### The record's tool list alone decides ownership

When `.agents/skills/.openspec-target` lists a tool, every name in OpenSpec's
`OPENSPEC_SKILL_NAMES` is OpenSpec's. 2.2.0 reads no other line of the record (its
`shared-skill-target.js` reads tool ids and an optional `own-files` token), so ETHOS reads it the
same way. A record that a 2.0 release wrote with `keep` lines now routes its kept packages to
OpenSpec as well, and 2.2.0 adds the bare name `openspec` to the twelve `openspec-*` names that
2.0.0 listed, so a package of that name under a record is OpenSpec's too. Every tool id that 2.0.0
knew is one that 2.2.0 knows, so no record that routed a package under 2.0.0 stops routing it:
fewer `skill_package_unregistered` gaps, never more. No governed checkout on this host has a
record.

Considered: parsing `keep` lines in ETHOS. Rejected: it would keep a rule that OpenSpec no longer
holds, a parallel reading of OpenSpec's own file.

### The longer requirement is refused earlier, under OpenSpec's gap

2.2.0 warns when a MODIFIED requirement's text is over 500 characters and longer than the accepted
text, and `--strict` turns the warning into a failure. ETHOS's archive readiness already refused
the same tree with `openspec_archived_requirement_invalid`, because the archived requirement fails
2.0.0's spec validation. The test of the 501-character case now expects
`openspec_validation_failed:change:<change>`. Probe (2026-11-29): 499 and 500 characters pass
under both releases; at 501, 2.0.0 fails only `validate --specs --strict` after the archive and
2.2.0 fails `validate <change> --strict`.

### The audit's two acceptances move to the new lock

The two acceptances bind the lock's SHA-256, and the move changes the lock. Their text asked for
their removal at the next dependency move; the owner chose on 2026-11-29 to rebind them to the moved
lock instead, with the same expiry (2026-12-17). Without them, the two advisories in npm 12.2.3's
bundled glob and minimatch pass only while npm 12.2.3 is observed as the registry's latest; a newer
npm, or a registry that cannot be observed, would block a tag. Their text now asks for removal at
the next supply move after this one.

Considered: removing them, which the old text asked for. Not taken: it leaves the tags of 12-05
and 12-12 exposed to an npm release that does not fix the bundled copies.

## Risks / Trade-offs

- An acceptance carried to a new lock → it accepts the same two bundled copies, no new artifact;
  the committed-records test refuses a record that names an artifact the lock does not hold.
- 2.2.0's internal modules change between releases → the bridge's import check names any missing
  name at load time, as it did here.

## Migration Plan

None for ETHOS's own tree. A governed repository takes 2.2.0 with its next ETHOS pin bump.

## Open Questions

None.
