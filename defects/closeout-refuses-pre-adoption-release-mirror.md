+++
title = "A closeout is refused when the declared release mirror stands at a pre-adoption commit beside the accepted line"
state = "closed"
since = "v0.2.0-beta.12"
fixed_in = "v0.2.0-beta.13"
workaround = "none"
+++

An accepted closeout under a declared `accepted_ff` release mirror is refused with
`repository_historical_identity_invalid` when the release branch stands at a commit made before
the adoption that the accepted branch does not descend from. The closeout moves both branches to
the candidate in one ref transaction, and the identity of the mirror's pre-state was asked of the
accepted head before that transaction, which does not descend from it. Met by a governed
repository under 0.2.0-beta.12 and reproduced in a fixture on 2026-12-01. Repaired by the Change
`fast-forward-prestate-identity` of the release after 0.2.0-beta.12: an effect's own fast-forward
of the accepted branch brings such a pre-state under the accepted identity. The candidate has to
hold the release branch's history first; without it the mirror policy answers
`release_mirror_diverged`. Under 0.2.0-beta.12 no supported path closes out such a repository.
