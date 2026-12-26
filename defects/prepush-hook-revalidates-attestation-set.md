---
title: "The pre-push hook validates the Attestation set again for every pushed ref"
state: "closed"
since: "v0.3.0-beta.1"
workaround: >-
  None known inside ETHOS: a push into a repository with a large Attestation set exceeds the
  publication push timeout, and the hook may not be bypassed without losing admission.
---

A `git push` into a repository with a large Attestation set times out in its own pre-push hook.
`ethos.adapters.repo.hook.protocol.execute_hook` runs `admission.admit_hook` without entering
`invocation_scope()`; only the reference-transaction path enters it. Without the scope
`invocation_fact` never caches, so `read_attestation_set` re-validates every member of
`refs/ethos/attestations-set` for each ref line the push updates. The publication timeout is
`seconds("git_history") + 2 * admission_seconds` (about 125 s), so the push is refused as a
timeout and the ref does not arrive.

DDWG reported this on 2026-12-27 from its history rebuild (DR-0013 step 3, 0.3.0-beta.1):
one tag push to GitLab took 134 s in the hook; a profile counted `read_attestation_set` 11 times
for 187 s, each time validating all 1880 members (20,680 `Attestation.model_validate_json`
calls); v4.0.0's GitHub push (124.5 s) and v4.0.1's GitLab push (125.66 s) timed out. Evidence
in DDWG's `build/evidence/dr0024-rewrite-prep/forge-recreate-20261226/hook-profile/`
(`prepush.prof`, `out.txt`, `rebuild-publish-ticket-3.log`).

Closed on 2026-12-27 by Change `prepush-invocation-scope`: the pre-push branch of `execute_hook`
enters `invocation_scope()`, so one hook process validates the set once and shares its
immutable reads across the pushed refs.
