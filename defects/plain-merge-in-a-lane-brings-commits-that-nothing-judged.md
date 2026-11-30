+++
title = "A plain Git merge in a Work Lane brings commits that nothing judged"
state = "open"
since = "v0.2.0-beta.12"
fixed_in = ""
workaround = "Merge with `ethos lane refresh-base --strategy merge`, which judges the commits that the merge brings."
+++

The hooks judge a commit in a Work Lane by itself: its message, its staged content and the move of
the Lane's ref. They do not judge the commits that a merge's second parent brings. So `git merge`
followed by `git commit` in a Lane takes history that holds a commit without a trusted signature,
where the continuation of `ethos lane refresh-base --strategy merge` refuses the same history with
`commit_signature_missing`.

Those commits are judged when the head is published: the range that the publication introduces is
refused with `commit_signature_missing` for such a commit, unless the peer's accepted branch
already holds it. Until then the Lane holds history that it cannot publish.

Found on 2026-11-30 by a probe under the installed hooks, with two unsigned commits of equal
shape, one that the declared peer's accepted branch held and one that no accepted branch held:
both merges were committed, and only the publication range of the second was refused. By the code,
the same holds for a commit whose message breaks the repository's commit grammar; that was not
run. The code that judges the move of a Lane's ref is the same in v0.2.0-beta.12; earlier releases
were not probed.
