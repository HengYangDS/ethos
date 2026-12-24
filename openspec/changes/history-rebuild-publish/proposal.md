## Why

A rebuilt history cannot leave its repository yet. The three repositories that wait for a rebuild
re-create their forge projects, and each empty project must receive two branches and 55 to 135 tags
whose commits no forge has seen.

Three things stop that today. A re-created tag has no release record that its publication can
follow. A person would derive and apply one request for each ref. And after Git has collected the
originals, the records of earlier acceptances no longer verify, so nothing publishes at all.

## What Changes

- `ethos publish --rebuild <record>` reports what each peer still lacks. With `--apply` it sends
  the tags one by one, the oldest first, and then the accepted and release branches. A stopped run
  continues with the same command.
- A peer that lacks any of these refs must otherwise be empty. ETHOS never replaces an original of
  a rebuild at a peer, whichever command or hook meets it.
- A tag that a rebuild moved publishes on the qualification of its original.
- Records from before a rebuild are read from the kept originals once the repository has dropped
  them.
- Rebuild readiness refuses to re-create the tag of a maintenance release and points to `retire`.
- The shared CI model keeps a manual start for the accepted and release branches.

Out of scope: creating, renaming or deleting a forge project, restoring its releases and settings,
and ending the originals.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: how a rebuilt history is published, qualified and read afterwards.
- `quality`: the shared CI model keeps a manual start.

## Impact

- `src/ethos/application/publication/`, `src/ethos/adapters/mutation/publication/`,
  `src/ethos/adapters/admission/publication.py`, `src/ethos/adapters/repo/release.py`,
  `src/ethos/adapters/repo/commit/` and `src/ethos/contracts/operations/publish.py`.
- `docs/reference/command-plane.md` and `docs/reference/commands.md`.
