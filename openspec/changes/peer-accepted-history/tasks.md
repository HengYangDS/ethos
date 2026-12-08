# Tasks

## 1. The merge takes a peer's accepted history

- [x] 1.1 Add `configured_peer_remotes`, `peer_accepted_refs` and `peer_accepted_history` to
      `adapters/repo/commit/integration.py`, pass the accepted history into the range judgement,
      and call the first from the commit-range gate. Done when the gate's existing cases pass
      unchanged. Read 2026-11-30 at 8e93e1e46: the whole pre-check passed, the 16 cases of the gate
      among its 8,198 passing tests.
- [x] 1.2 Name the accepted history in the merge continuation and admit a configured peer's
      accepted-branch tracking ref in the source rule, both by the declaration that the Lane's head
      holds, with the file that it names judged in that commit. Done when the new module's cases
      pass: the peer's branch merged with and without a named source, the four refused tracking
      refs, a committed declaration with a gap, one that names a file which only the worktree
      holds, one that does not parse and one that does not decode, a declared path judged alike in
      a commit and in the worktree, a Work Lane source whose unsigned commit a peer holds and one
      that no peer holds, a peer ref that the checkout never observed and one that moved, history
      that declares its own peer, and the judgements of a second peer and of the same peer's
      release branch. Read 2026-11-30 at 7bef96816, the last commit that changes code: the module's
      19 cases pass on Python 3.12, 3.13 and 3.14.

## 2. Requirement texts and records

- [x] 2.1 Carry the texts into the spec delta of `repository-transaction`, the modified requirement
      whole. Done when strict validation accepts the Change. Read 2026-11-30 at b0d2c79e0: strict
      validation reports the Change valid.
- [x] 2.2 Put the English texts and their Chinese meaning to the owner. Done when the owner has
      decided them, before the lane lands. Decided by the owner on 2026-11-30: both texts stand as
      this Change holds them. Which release ships them is not decided here.
- [x] 2.3 Add DR-0041 (`docs/decisions/dr-0041-peer-accepted-history-in-a-merge.md`) with its index
      line in `docs/decisions/README.md`, name the second kind of source in the reference page
      (`docs/reference/integration-and-release.md`), close the known defect entry
      (`defects/forge-accepted-history-with-foreign-unsigned-commits.md`) and add the changelog
      entry (`CHANGELOG.md`). Done when the documentation gates pass on the head. Read 2026-11-30 at b0d2c79e0: the record, its index line, the reference
      page, the closed entry and the changelog entry are in the head, and the documentation gates
      pass there.
- [x] 2.4 Enter the two known defects that the Change names or met: a plain Git merge in a Lane,
      and a declared CI file path that the system refuses. Done when both entries are under
      `defects/` and the documentation gates pass on the head. Read 2026-11-30 at b0d2c79e0: both
      entries are in the head, and the documentation gates pass there.

## 3. Lane only

- [x] 3.1 Pass the pre-check and readiness at the lane head. Done when each passes on the committed
      head. Read 2026-11-30: the whole pre-check passed at 8e93e1e46 with 8,198 tests passed, 1
      skipped and no finding; the two commits after it change Markdown only, and the static
      pre-check passes at b0d2c79e0. The readiness tier passed at b0d2c79e0 with 28 gates passing
      and none failing.
