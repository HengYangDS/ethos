# Proposal

## Why

A release tag is still supplied by hand: `ethos land --release --tag v<version>`. The committed
version already decides what a correct tag is — the release check refuses any name other than `v`
followed by that version — but whether a tag exists, and which spelling it takes, remains the
caller's to remember. A release can therefore be requested without one, and on an aligned mirror it
then validated as a no-op that reported `released` (defect `release-unchanged-reports-released`,
repaired in `release-unchanged-result` by reporting `unchanged` rather than by naming the version).
The owner confirmed on 2026-12-05 22:41 (「对」) that the tag is derived from `VERSION`, so a release
cannot report `released` without a tag that names the version it shipped.

## What Changes

- The release selection computes its tag from the committed version owner when the request names
  none: `v` followed by the version `committed_release_version` resolves. A request that names a tag
  keeps it only when it equals the derived name; a different value blocks as it does today.
- The derived name and the existing check use one rule: `release_tag_policy` stays the only owner of
  "is this the version's tag", and derivation reads the version and the declaration the same way,
  so the two cannot disagree. A release now always runs the changelog check that policy owns.
- **BREAKING** for a release request that named no tag: an aligned mirror release that used to
  validate without any effect now creates the derived signed tag. The same request produces a
  release object where it produced none before. Every release also runs the tag policy that only a
  tagged release ran: a repository without a declared `v*` tag pattern, or whose changelog does not
  name the version, can no longer make a tagless ref move.
- A repeat is `unchanged`: when the derived tag already exists, peels to the released head and
  passes the existing trust and naming checks, the selection applies nothing and reports
  `unchanged`, carrying the stored request's effect Attestation. A stored request that has no
  Attestation yet was interrupted after its ref transaction, and recovery still finishes it.
- A base (maintenance) release gets its tag the same way. The requirement that a base release name a
  tag then follows from derivation, so the check that refused a tagless base release is deleted
  together with the path that could reach it.
- `--tag` stays a declared, optional assertion: given, it must equal the derived name; absent, it is
  derived. Removing the option waits until no caller passes it.
- Out of scope: repairing or verifying each governed repository's version carrier and its first
  derived release. Each repository does that in its own Change, as the owner's landing order states.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: the release-tag requirement derives the tag from the committed version,
  and the aligned-release scenarios state the derived tag's real result.

## Impact

- Product: `src/ethos/adapters/repo/release.py` (derivation beside the existing policy check),
  `src/ethos/adapters/mutation/accepted/release.py` (selection, effect gate and the repeat),
  `src/ethos/contracts/operations/land.py` (the `--tag` declaration text).
- Spec: the release-tag and aligned-release scenarios in
  `openspec/specs/repository-governance/spec.md`.
- Defect record: `defects/release-unchanged-reports-released.md` closes when this lands.
- Release callers: the reference-transaction hook's next action, the hosted release job and the
  release journey pass `--tag` today; all keep working as the assertion. Every governed repository
  reaches the derived path at its next release; 27 of the 29 under `~/projects` declare
  `mirror = "accepted_ff"` (read for the defect record on 2026-12-04).
