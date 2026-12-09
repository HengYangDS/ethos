---
title: "A push refused by a peer's required status check names the same probe as its next step"
state: "open"
since: "v0.2.0-alpha.5"
workaround: >-
  Publish the same commit to a proposal ref on that peer first, let the required check pass on that
  commit, then probe and apply the publication again (inferred from GitHub's per-commit checks, not
  run).
---

When a peer refuses the push of an `ethos publish` apply, as GitHub does with `GH006` for a
protected branch whose required status check has not yet run on the new commit, the result is
`block` with `publication_push_failed:<peer>:<remote>`
(`src/ethos/adapters/mutation/publication/execution.py:187-195`). The peer's message is kept in the
attestation's `attempts[].stderr`; unless a pre-push report names a step, the next action is the
same `--probe-remote` publish (`src/ethos/application/publication/operation.py:359-400`), which
meets the same refusal. Reported from a governed repository under v0.2.0-beta.13 on 2026-12-05; read
at dev `1b38ef741` on 2026-12-09, not run; `since` holds the gap code, its next step there was not
read.
