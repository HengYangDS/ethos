# Proposal

## Why

On 2026-12-04 the `proxy` session released openai-responses-proxy 8.0.2 on 0.2.0-beta.12 and read
its own result as a release. Its payloads are under
`/Users/yheng/projects/openai-responses-proxy/.git/ethos/payloads/land/`.

- 00:57:41 preview: `pass`, `ready_to_release`, `data.tag: ""`, `data.version: {}`, `next.argv` the
  same selection with `--apply --authorize`.
- 00:58:13 apply of exactly that argv: `pass`, `released`, `next.kind: done`, `why: released`,
  `tag: ""`, no `tag_oid`, no attestation. Nothing was created.
- The hand-made `git tag -s v8.0.2` was then refused by the reference-transaction hook, which named
  `--tag`, and `land --release --tag v8.0.2` passed at 01:02:51.

The transition is correct and specified: `openspec/specs/repository-governance/spec.md` already
says an aligned release with no requested tag validates "without a ref update or new effect
Attestation". What the result says is wrong. `state` is `released` on the apply path whether or not
the apply carried an update; `next.why` follows `state` (`src/ethos/result.py`), and `continuation`
is `done` when `next_action` is empty, so a validation is reported as a completed release. The
preview is the same defect one step earlier: it hands back an apply that cannot produce an effect.

## What Changes

- `land --release` reports `unchanged` for an aligned tagless selection, in the preview and in the
  apply alike, and hands back no apply continuation. A selection that names a tag, or whose release
  ref actually moves, keeps `ready_to_release` and `released`.
- A repeat of a released request is the same defect one step later: the stored plan made it report
  `released` and apply again. When a tagless selection's release ref already names the requested
  object, ETHOS reads that ref and reports `unchanged`, applying nothing.
- The one predicate already in the code, `tag or previous != head`, decides both: it already gates
  the effect at the request's two other reads. This change names it once instead of restating it.

Not breaking for any caller that acts on a reported change: those results keep their words. A
caller that reads `released` from a no-op apply now reads `unchanged`; that is the correction.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: the aligned-release scenario states the result word for a selection that
  names no change, and its absence of an apply continuation.

## Impact

- Product: `src/ethos/adapters/mutation/accepted/release.py`.
- Spec: one scenario in `openspec/specs/repository-governance/spec.md`.
- Defect record: `defects/release-unchanged-reports-released.md`.
- Every governed repository that declares `mirror = "accepted_ff"` reaches this path whenever it
  releases without a tag; 27 of the 29 under `~/projects` do.
