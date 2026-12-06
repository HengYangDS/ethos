+++
title = "A proposal ref is refused when its Lane merged a peer's release-branch history that holds unsigned commits"
state = "closed"
since = "v0.2.0-beta.12"
fixed_in = "v0.2.0-beta.14"
workaround = "none"
+++

A Work Lane that merged a peer's release-branch history, as the closeout of a release mirror
beside the accepted line requires, cannot publish its proposal ref when that history holds
commits that a contribution may not introduce, such as unsigned commits. `ethos publish --ref
refs/heads/proposal/<name> --probe-remote` blocks with `commit_signature_missing` for each of
them, and with `commit_subject_invalid` where a subject does not conform, although the peer's
release branch already holds those commits. The range of a new proposal ref is counted from the
peer's accepted branch, and the only other baseline is a completed signature repair. Reported by
a governed repository under 0.2.0-beta.12 and reproduced in a fixture on 2026-12-01. The closeout
of the merged head and the delivery of the accepted branch and the release branch afterwards
pass; what stays refused is the proposal ref of the one head that carries that history. The
entry `forge-accepted-history-with-foreign-unsigned-commits` holds the neighbouring case of the
accepted branch's own catch-up.

Closed by 0.2.0-beta.14. Read at the release head: a new proposal ref excludes the commits that the declared remote's release branch reaches, read from `refs/remotes/<remote>/<release_branch>`; `src/ethos/adapters/repo/commit/integration.py` names them as `release_exclusion` in the range report, and `src/ethos/adapters/admission/publication.py` builds the `^<release_exclusion>` baseline that the refused probe's `git log` continuation carries.
