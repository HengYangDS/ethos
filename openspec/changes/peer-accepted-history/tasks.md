# Tasks

## 1. The merge takes a peer's accepted history

- [ ] 1.1 Add `configured_peer_remotes`, `peer_accepted_refs` and `peer_accepted_history` to
      `adapters/repo/commit/integration.py`, pass the accepted history into the range judgement,
      and call the first from the commit-range gate. Done when the gate's existing cases pass
      unchanged.
- [ ] 1.2 Name the accepted history in the merge continuation and admit a configured peer's
      accepted-branch tracking ref in the source rule, both by the declaration that the Lane's head
      holds, with the file that it names judged in that commit. Done when the new module's cases
      pass: the peer's branch merged with and without a named source, the four refused tracking
      refs, a committed declaration with a gap, one that names a file which only the worktree holds,
      one that does not parse and one that does not decode, a declared path judged alike in a
      commit and in the worktree, a Work Lane source whose unsigned commit a peer holds and one
      that no peer holds, a peer ref that the checkout never observed and one that moved, history
      that declares its own peer, and the judgements of a second peer and of the same peer's
      release branch.

## 2. Requirement texts and records

- [ ] 2.1 Carry the texts into the spec delta of `repository-transaction`, the modified requirement
      whole. Done when strict validation accepts the Change.
- [ ] 2.2 Put the English texts and their Chinese meaning to the owner. Done when the owner has
      decided them, before the lane lands.
- [ ] 2.3 Add DR-0039 with its index line, name the second kind of source in the reference page,
      close the known defect entry and add the changelog entry. Done when the documentation gates
      pass on the head.
- [ ] 2.4 Enter the two known defects that the Change names or met: a plain Git merge in a Lane, and
      a declared CI file path that the system refuses. Done when both entries are under `defects/`
      and the documentation gates pass on the head.

## 3. Lane only

- [ ] 3.1 Pass the pre-check and readiness at the lane head. Done when each passes on the committed
      head.
