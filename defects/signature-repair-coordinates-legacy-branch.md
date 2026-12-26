---
title: >-
  An old signature-repair record with the retired branch names refuses later restore and
  retirement
state: "open"
since: "v0.3.0-beta.1"
workaround: >-
  None inside ETHOS while the record is validated: the hook refuses a backward move of an accepted
  ref, so a repository recovers only with the owner's authorization, resetting local refs with
  hooks bypassed and redoing the Change linearly.
---

`ethos lane restore-accepted` and `ethos publish --retire` fail with
`signature_repair_source_coordinates_mismatch` when a repository holds a completed signature-repair
Attestation from before the retired `[branch_roles]` table left `.ethos/workspace.toml`. The check
runs from `accepted_provenance_heads` through `accepted_provenance` and `completed_signature_repair`
to `_validate_historical_source` (`src/ethos/adapters/repo/commit/repaired.py`), which compares the
record's coordinates with the policy re-read at the repair's old commit. At that commit the
`.ethos/workspace.toml` still declares `accepted_branch = "accepted/controlled-web-ingestion"` and
`candidate_branch = "candidate/controlled-web-ingestion"`, and its refs name
`refs/heads/accepted/controlled-web-ingestion`; `strict_source_branch_role_policy` reads only
`release_mirror` from that table and re-derives `accepted_branch = dev` and `candidate_branch =
candidate/dev`, so the recorded legacy names fail the equality check. The repository identity,
`policy_sha256` and `payload_sha256` match.

Measured on `web-ingestion-benchmark` on 2026-12-26 by session `网页信息获取`: of two records
only the 2026-10-14 one (old `e4625c7471583ae9aa7c774f23bcdddd969092d4`, effect
`commit-signature` and observation `signature-repair-attempt`) fails; the 2026-12-02 record (`old
9f31508d29`) matches on all fields. While `restore-accepted` is refused, the
reference-transaction hook keeps refusing backward moves of the accepted refs
(`accepted_ref_move_not_candidate_head`, `accepted_ref_move_not_fast_forward`), so the
recovery path of the closed entry
`accepted-ref-no-recovery-to-attested-head` is blocked. This is the same gap code as
[history-repair-source-pruned](history-repair-source-pruned.md), which names a pruned source commit
as its cause; this entry is the legacy branch names in the record.
