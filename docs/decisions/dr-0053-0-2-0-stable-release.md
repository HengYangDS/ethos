---
subject: ethos:decision:0-2-0-stable-release
role: decision
state: canonical
decision_id: DR-0053
decision_status: accepted
date: 2026-12-23
relations:
  current_owner: ../../openspec/specs/distribution/spec.md
  updates: DR-0048
---

# DR-0053: The 0.2.0 Stable Release Is Cut on the Day Its Chain Completes, Without a Release Candidate

Purpose: preserve the owner's direction to push the formal 0.2.0 release forward, the stage evidence
and the two gate rows that this release waives, the facts the release instead carries, and when the
record is spent.

See also: [DR-0048: The Gate Keeps the Two Rows Under Work, and 0.2.0 Keeps Its
Freeze](dr-0048-gate-keeps-the-rows-under-work.md), whose freeze and waived-row rule this record
applies; [DR-0052: The Tag Day of 0.2.0-beta.18 Is the Day Its Acceptance Chain
Completes](dr-0052-beta-18-tag-day.md), whose words of 2026-12-21 10:10:43 this record carries to
the stable release; [DR-0029](dr-0029-release-candidate-gate-successor.md) and
[DR-0040](dr-0040-scope-cut-to-rows-with-work.md), whose revisit this record invokes.

## Context

The distribution specification requires a release candidate to be a beta that adopters used for 72
hours without a new blocking defect, and a stable release to be a release candidate that adopters
used for 7 days without a blocking defect. DR-0029 put the candidate at 2026-12-26 at the earliest
and the stable release at 2027-01-02 at the earliest; DR-0048 kept that freeze and left the day of
each tag to DR-0029's derivation. DR-0052 moved the tag day of `0.2.0-beta.18` alone to the day its
acceptance chain completed, and the tag was made on 2026-12-22 at `75c0a7def`.

`0.2.0-beta.18` is the last prerelease before the stable target, and no release candidate was cut.
On 2026-12-23 the release lead prepared the formal `0.2.0` release. The owner directed it on
2026-12-22 23:38:26, after clearing the GitHub `release` environment's required reviewers (D-198,
23:37:17): 「推进正式发版，你自行做最佳决策，要求全面干净彻底，追求理想终态，上位本质思考」. He
had already said on 2026-12-21 10:10:43 「为什么保持原日期？越快越好啊」, and on the same day
that every
ETHOS task is as fast as possible (owner-words D-194, D-195). The two gate rows that DR-0048 kept
under work — `store-retention` at 17 of 18 and `proof-output-scratch` at 14 of 18 at dev
`31e7b19eb` — are not done; D-191 left both with the product build line and exempt per DR-0040 if
they did not land by the tag.

The release pipeline itself admitted only prerelease product versions (the assembler refused a tag
without a prerelease suffix, the publication step marked every GitHub release a prerelease, and the
journey refused a stable tag). The Change `release-stable-version` repairs that before this
release; its tree is part of the 0.2.0 release head.

## Decision

- **The owner's direction decides the day.** For 0.2.0 alone, the stable release is tagged on the
  day its acceptance chain completes, 2026-12-23 at the earliest, and is not held for DR-0048's
  2026-12-26 freeze or for DR-0029's 2027-01-02 stable date.
- **The stage evidence is waived for 0.2.0 alone.** No release candidate was cut and no adopter
  observation of 72 hours or 7 days took place. The specification's requirement "Release
  candidates and stable releases follow adopter use" stays as written for every later release;
  this record records that 0.2.0 does not meet it at its tag and names what the release uses
  instead: `0.2.0-beta.18` passed hosted qualification on both forges at `75c0a7def` and its
  copies run passed with no new required gap, and the 0.2.0 release head carries its own full
  proof, hosted qualification on both forges, rehearsal and copies run.
- **The two kept gate rows leave 0.2.0 by waiver.** By DR-0048's revisit and DR-0040's rule, the
  rows `store-retention` and `proof-output-scratch` leave the 0.2.0 gate by waiver and the release
  entry names them. They are not cut: they stay open rows and return with 0.2.1's first batch
  beside the eight that DR-0048 moved there, unless a later record places them.
- **Nothing else is waived.** DR-0029's copies-run rule (a new required gap or refusal of a tree
  that passed its predecessor is not waived here), hosted qualification, R14 and the law freeze
  stand as written. A copies-run gap that still needs a waiver gets its own record.
- **Scope.** 0.2.0 only. DR-0048's freeze for later releases and the specification's stage rule
  are unchanged.

## Alternatives Rejected

- **Wait for 2026-12-26, cut a release candidate, and wait 72 hours and seven days.** Rejected by
  the owner's 2026-12-22 23:38:26 direction to push the formal release, and by his words of
  2026-12-21 10:10:43 and D-194 and D-195 against waiting for dates.
- **Tag 0.2.0 as a prerelease.** Rejected: a formal release marked a prerelease misstates its
  stage; the release pipeline is repaired to publish a stable release without that mark.
- **Claim the gate meets its kept rows.** Rejected: a tag may not state a gate reading it does not
  hold; the waiver is named in the release entry, as DR-0040's revisit requires.

## Consequences and Boundary

- `v0.2.0` is tagged on the day its acceptance chain completes; the CHANGELOG entry is dated the
  tag's day and names: that no release candidate and no observation period preceded it (waived by
  this record under the owner's 2026-12-22 23:38:26 direction), the two waived rows, and the
  not-qualified journeys the target does not declare.
- No product code, specification, policy or checker changes; the record waives evidence for this
  release alone.

## Evidence and Revisit

- Owner words: 2026-12-22 23:38:26 in this session's conversation; owner-words D-197 (task, added
  2026-12-23), D-198 (decision, `清掉 required_reviewers`), D-194, D-195; the local due file
  `build/runtime/work/hardening/lane/due/0.2.0-release.md` carries the plan and the readings.
- Gate reading: `weekly-page/rows.py` at dev `31e7b19eb` (rows in the gate 2 of 23:
  `store-retention` active, `proof-output-scratch` active).
- Decided by the owner on 2026-12-22 and carried out by the release lead under his delegation.
  Revisit after 0.2.0 ships, where the record is spent, and retire it with DR-0029 and DR-0048.
