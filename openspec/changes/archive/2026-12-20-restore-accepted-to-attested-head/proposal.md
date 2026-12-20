# Proposal

## Why

An accepted ref moved to an unpublished local commit without a closeout is stuck. The
reference-transaction hook refuses `git reset` (`accepted_ref_move_not_fast_forward`), a revert keeps
the commit in accepted history, and `land` offers only forward moves. ETHOS can already derive the
last attested accepted head from the closeout's `effect:git-ref-update` Attestation, yet no operation
restores the ref to it (`defects/accepted-ref-no-recovery-to-attested-head.md`).

## What Changes

- Add `ethos lane restore-accepted` in preview and apply modes. It reports the accepted ref's current
  unattested head, the last attested accepted head, the Attestation that attests it, and the
  worktrees checked out on the accepted branch; an authorized apply moves the accepted ref to the
  attested head through the existing Git effect executor and ref-intent admission.
- Record the restore as one `effect:accepted-restore` Attestation before the ref moves, carrying the
  exact coordinates and the compiled plan. The reference-transaction hook admits that one move, and
  only that move, when the intent and the record agree.
- Sync the worktrees on the accepted branch to the restored head, as signature repair does.
- Leave the remote accepted ref out of scope: the defect concerns a local commit, and publication of
  a restored head joins the push and publication transition through one named extension point.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `command-plane`: the `ethos lane` command family gains `restore-accepted`, with its request, its
  preview and apply operations, and its report.
- `repository-governance`: accepted-ref admission gains the one recorded restore transition from an
  unattested accepted head to its last attested accepted head.

## Impact

- New code: the restore adapter and its coordinate helpers, one hook admission report, one command
  contract and catalog row, one application entry point.
- Changed admission: `ref_move_policy` and `git_admission` chain the restore report beside signature
  repair; refs moved without the matching intent and record remain refused.
- New Attestation predicate `effect:accepted-restore` with lifetime lineage `accepted:<restored
  head>`; new gap codes in `contracts/codes/gaps.toml`.
- Reference docs: `docs/reference/command-plane.md` and the generated `docs/reference/commands.md`.
- No new dependencies and no change to the behaviour of existing commands.
