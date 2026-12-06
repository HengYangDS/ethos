+++
title = "An aligned tagless `land --release` reports `released` although it changed nothing"
state = "closed"
since = "v0.2.0-alpha.5"
fixed_in = "v0.2.0-beta.14"
workaround = "Release with `--tag v<version>`; the tag makes the effect real and writes the attestation. From `release-tag-from-version` on, the tag is derived and no workaround is needed."
+++

Reported by the `proxy` session on 2026-12-04 while releasing openai-responses-proxy 8.0.2 on
0.2.0-beta.12. It had pushed `main` by hand, so the release ref already equaled accepted and the
request named no tag. The preview said `ready_to_release` and handed back an apply; the apply of
exactly that command said `released`, `next.kind: done`, with `tag: ""`, `version: {}`, no
`tag_oid` and no attestation. Nothing was created.

The effect gate is correct: spec `repository-governance`, "Aligned release has no requested
change", admits validation without a ref update or new attestation. The completion word is what
lied. `state` was `"released" if apply else "ready_to_release"`, unconditional on the pass path, and
the preview's `next_action` handed back an apply that could only be a no-op.

The word has read that way since it shipped in v0.2.0-alpha.5 (d57837614); `git merge-base
--is-ancestor d57837614 v0.2.0-alpha.5` holds.

The repair is in Change `release-unchanged-result` on `work/20261204-release-unchanged`: one
predicate, `ReleaseSelection.reserves_update`, decides the lock, the effect and the word, and an
aligned tagless selection reports `unchanged` with no continuation. The same read also covers a
repeat of a released request: when the release ref already names the requested object, the result
reports `unchanged` and applies nothing instead of replaying the stored plan. The entry closes when
that change lands and a release carries it.

Change `release-unchanged-result` corrected the word. Change `release-tag-from-version` removes
the tagless path itself: a release request derives its tag from the committed version, so an
aligned release creates that tag and reports `released`, and a repeat whose tag already holds the
release reports `unchanged`. The entry stays open, with `fixed_in` empty, until a release carries
that Change.

Scope: 27 of the 29 governed repositories under `~/projects` declare `mirror = "accepted_ff"`, so
every aligned mirror release reaches this path when it is run without a tag. No product code reads
the `state` word; one test asserts it.

Closed by 0.2.0-beta.14. Read at the release head: `_RELEASE_STATE` in `src/ethos/adapters/mutation/accepted/release.py` holds only the two applying pairs and every selection that applies nothing reports `unchanged`, in the preview and the apply alike, with no apply continuation.
