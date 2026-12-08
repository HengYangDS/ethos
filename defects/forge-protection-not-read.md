---
title: "A Forge's branch protection and required checks are never compared with the declaration"
state: "open"
since: "v0.2.0-beta.1"
workaround: >-
  After a change of the release binding or of the checks, read each Forge's protection and required
  checks by hand and compare them with `.ethos/release.toml`.
---

The release binding declares the protected refs, and when it lists `[protected_refs].branches` the
release policy compares them with the branch roles. The protection itself and the checks that each
Forge requires before a merge are set on each Forge by hand. No code reads them back, so a Forge
whose protection or required checks drifted from the declaration passes every gate. The generated
GitLab rules read only whether a ref is protected (`$CI_COMMIT_REF_PROTECTED`, in
`.config/ci/verification.cue`). The proposed Change `forge-state-read-back` covers the read-back and
has no code yet. Read in the source on 2026-11-27 (`rg` over `src/ethos` for `required_status`,
`branch_protection`, `protected_branches` and `rulesets`), read again on `dev` 8a60f0c90 on
2026-12-09; not run. `since` is the first release read; none of those names is in its source either.
