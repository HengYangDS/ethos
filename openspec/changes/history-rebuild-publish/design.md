## Context

`history-rebuild-apply` moves every declared ref in one local transaction and keeps the originals in
a side repository. DR-0055 fixes the order of publication: tags first, oldest first, then branches,
into an empty peer. See proposal.md for the reason.

One publication plan has one source object, and a request takes one tag. The branches of a rebuilt
history publish today without a change, because the accepted head's own record is found through the
rebuild's pairs.

## Goals / Non-Goals

**Goals:** one command that any interruption can stop and that continues; no push over an old
project; no second judgement of a rebuilt commit; the same answers after Git collected the
originals.

**Non-Goals:** a second publication contract; any call to a forge's API.

## Decisions

### 1. The batch runs today's publications

`application/publication/rebuilt.py` derives one request for each step and applies it by its
receipt, through the function that already serves `ethos publish`. Every push therefore has its own
admission, exact lease, pre-push hook and Attestation, and the plan's contract stays as it is.

The branches' request is derived first, before any tag is sent. A missing proof of the rebuilt head
then stops the run while the peers are still empty.

_Rejected:_ one push of all refs. A forge that limits the size of a push would refuse it, and the
hook would judge every ref anyway.

### 2. What the peer holds decides, not a receipt

The command lists each peer's branches and tags once. A peer that lacks a ref may hold only refs of
this rebuild, at the value they have here or the value the rebuild gave them. Anything else is
`rebuild_peer_not_empty:<peer>`.

The listing needs no memory of earlier runs: a new project can hold a rebuilt object only because
it was sent there. The check comes first because of the rename. Until a new project claims the old
address, both forges redirect it to the renamed old one.

### 3. Push admission never replaces an original

`push_admission_report` refuses an update whose old value is one of the originals of an applied
rebuild. It serves `ethos publish` and the pre-push hook, for branches and tags alike. The rebuild
answers as a repair does elsewhere, and a repair may replace a peer's branch. For a rebuild that
would overwrite the project from which it can still be undone.

### 4. A moved tag finds its original by the pairs

`mapped_release_provenance` reads a re-tag receipt or, without one, the pair of the tag object. The
original's release record then qualifies it, as DR-0018 decides. The pair names the original's
commit as well, so the original tag need not exist here.

### 5. Old records fall back to the originals

Three reads name commits from before a rebuild: a recorded effect's repository identity, the tree
that a recorded proof proved, and an archived Change's place. Each reads the repository first and
then, if the object is gone, the originals, which Git attaches to that one process through
`GIT_ALTERNATE_OBJECT_DIRECTORIES`.

_Rejected:_ a permanent `objects/info/alternates`. Git skips an object that an alternate holds, so a
later commit could depend on the side repository.

### 6. What no adopter needs is not built

The release records and the one landed rebuild record of the three repositories were counted on
2026-12-24.

- **Maintenance releases:** none of the 150 release records has a maintenance base. Readiness
  refuses to re-create such a tag, instead of a reader that maps its base.
- **A record of each retired tag's absence:** the landed record retires no published ref.
- **Kept proposal branches:** none is declared. One would be published from its own worktree.
- **Marker pairing through the pairs:** no path judges a rebuilt commit, so nothing asks for it.

### 7. A manual start stays possible

Switching CI on starts nothing for refs that were already pushed. The shared model already lets a
person start the accepted and release branches on both forges. A requirement and a test on its
output keep that.

## Risks / Trade-offs

- [Each step is admitted four times for each peer, the last time by the pre-push hook] → two peers
  take about 25 seconds for one step on a busy host. The run can be stopped at any time, and
  `--peer` lets two runs serve two peers at once.
- [A repository that requires the peer identity check scans a tag's whole range] → the oldest tags
  go first, so each range is one release. None of the three repositories requires the check.
- [A second rebuild of one repository] → its tags have the first rebuild's pair and no release
  record of their own, so readiness refuses to re-create them.
- [The originals are deleted by hand] → the fallback finds nothing and the reads refuse as today.
  Ending the originals is a Change of its own.

## Migration Plan

Nothing changes for a repository without an applied rebuild. DR-0055 names the one release rule: no
release ships the apply without this Change.
