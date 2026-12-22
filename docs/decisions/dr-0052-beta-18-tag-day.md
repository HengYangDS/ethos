---
subject: ethos:decision:beta-18-tag-day
role: decision
state: canonical
decision_id: DR-0052
decision_status: accepted
date: 2026-12-21
relations:
  current_owner: ../../openspec/specs/distribution/spec.md
  updates: DR-0048
---

# DR-0052: The Tag Day of 0.2.0-beta.18 Is the Day Its Acceptance Chain Completes

Purpose: preserve the owner's move of the 0.2.0-beta.18 tag day from DR-0048's 2026-12-26 freeze to
the day the release's acceptance chain completes, the words that made it, why the move is this
release's alone, and when the record is spent.

See also: [DR-0048: The Gate Keeps the Two Rows Under Work, and 0.2.0 Keeps Its
Freeze](dr-0048-gate-keeps-the-rows-under-work.md), whose freeze sentence this record adds to, and
[DR-0029: The Release Candidate Gate Gains the Law, and Its Dates Become Earliest
Dates](dr-0029-release-candidate-gate-successor.md), whose rules this record leaves as written.

## Context

DR-0048 keeps 0.2.0's freeze at 2026-12-26 and leaves the day of each tag to DR-0029's own
derivation. On 2026-12-21 the Change `beta-18-release` prepared the entry and the release head for
`0.2.0-beta.18`, the frozen beta's name since D-185. D-190 (07:22:18, 「1 本会话领（推荐）」) gave
this session the release's preparation, and D-192 (08:10:17, 「为什么要等，现在就可以做」) started
the Change before the day. This session told the 重新思考工作 session that the tag day stayed
2026-12-26, and the owner answered on 2026-12-21 10:10:43: 「为什么保持原日期？越快越好啊」. The tag
moves to the day the acceptance chain completes. The chain completes on 2026-12-22: the copies
run found a new required gap on web-ingestion-benchmark, and on 2026-12-22 11:07:49 the owner
chose the complete path (「采取完整彻底的方案，需要哪些步骤」), so that tree's repair landed on its
own dev first, the copies run was repeated, and the tag is made on 2026-12-22.

The owner-words ledger refused the entry for these words: its `symphron` record status reported
its body changed outside the product (line 3347, and entries D-194 and D-195 that the ledger does
not hold), so this record, the Change design and the release's local due file carry his words and
the time.

## Decision

- **DR-0048 stands except as written here.** Its freeze, its gate reading and DR-0029's rules are
  unchanged; this record moves the tag day of 0.2.0-beta.18 alone.
- **The tag day.** For 0.2.0-beta.18 alone, `v0.2.0-beta.18` is tagged as soon as its acceptance
  chain completes — the Change `beta-18-release` accepted, the full proof at the archive head
  passed, the release landed, and both peers carry it — on 2026-12-22, the day the chain
  completes. The tag is not held for DR-0048's 2026-12-26 freeze.
- **The entry names the tag's day.** The 0.2.0-beta.18 entry in `CHANGELOG.md` is dated 2026-12-22,
  the tag's day. It was dated 2026-12-21 when the Change prepared the entry; the follow-up moved
  it to the tag's day and the Change design records why.
- **Scope.** 0.2.0-beta.18 only. A later release returns to DR-0048's reading unless the owner
  moves its day in words of its own, recorded by a later record.
- **No rule changes.** No product code, specification, policy or checker changes; this record
  records the owner's choice and adds no obligation.

## Alternatives Rejected

- **Keep the tag on 2026-12-26 and wait.** Rejected by the owner's 10:10:43 words: holding the
  tag would wait five days for a date DR-0029's derivation does not make a reason to wait.
- **Move the freeze for every release.** Rejected: the owner asked for this tag's day, not for a
  new date of the gate; DR-0048 keeps its reading for what follows.
- **Leave the words only in the Change design and the local due file.** Rejected: after the Change
  archives, `docs/decisions/` would still assert a day this release crosses, and the owner-words
  ledger refused the entry, so the repository's decision record is the durable carrier.

## Consequences and Boundary

- 0.2.0-beta.18 is tagged on 2026-12-22 while DR-0048's 2026-12-26 freeze reading still stands for
  later releases.
- The release entry states 2026-12-22; no code or gate reads that date, and a tag that falls on
  another day is met by moving the entry's date and noting it in the Change design, not by this
  record.
- The two gate rows that D-191 left with the product build line (`store-retention` at 17 of 18 and
  `proof-output-scratch` at 14 of 18) remain exempt per DR-0040 if they do not land by the tag;
  this record changes no row.

## Evidence and Revisit

- The owner's words of 2026-12-21 10:10:43 are in this session's conversation only; the
  owner-words ledger refused the entry, and its `symphron` record status reported the mismatch.
  The Change design records them in decisions 3 and 7.
- DR-0048's bullet "The freeze stays at 2026-12-26; no date is written." carries the mark of this
  record; the index row of DR-0048 reads "Accepted, updated by DR-0052". This record was first
  numbered DR-0050 and renumbered to DR-0052 before it landed, because another lane
  (`source-budget-recheck-reading`) also prepared a DR-0050 and keeps that number.
- Decided by the owner; prepared for the record by the release lead of 0.2.0-beta.18. Revisit after
  0.2.0 ships, where the record is spent, and retire it with DR-0029 and DR-0048.
