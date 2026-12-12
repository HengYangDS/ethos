# Design

## Context

`content.reviewed_content` binds a lane's index by the listing it stages, not by the file's
identity, because Git may replace the index file when it refreshes its stat cache
(`src/ethos/adapters/mutation/lane_retirement/content.py`). Two tests prove the two sides of that
rule with a real `git status`: a refreshed index keeps a staged-bound receipt, and a receipt
written before staged binding, which names the file's identity, refuses once the file changes.
Both need Git to replace the file, and Git does so from `status` only when it may take its optional
lock and an entry changed or is racily clean. The tests' `git` helper inherits the process
environment, so an ambient `GIT_OPTIONAL_LOCKS=0` would also stop the write.

## Goals / Non-Goals

**Goals:** both tests reach Git's rewrite of the index whatever the host's load, and still fail
when Git does not replace the file.

**Non-Goals:** no change to the product's binding of a reviewed index, to its refusals, or to any
other retirement test.

## Decisions

1. **Make the entry racy instead of waiting or retrying.** Git treats an entry as racily clean
   when its recorded modification time is not older than the index file's. Setting the index
   file's modification time to a tracked file's own time makes that entry racy whatever the host's
   load, and `git status`, run with `GIT_OPTIONAL_LOCKS=1`, then rewrites the index. The file is the
   first that `git ls-files` lists, so the helper does not depend on the fixture's file names. A
   sleep or a retry would only make the race rarer. A time of zero is not used: Git reads a zero
   index timestamp as unknown and treats no entry as racy.
2. **The helper asserts Git's replacement.** After `git status` the helper requires a new inode.
   The modification time it sets would by itself change the identity that the last test binds, so
   without the inode check that test could pass on the helper's own write rather than on Git's
   refresh.
3. **The helper stays in the test file.** Both callers are in this file and no other test depends
   on a read rewriting the index; a shared support module would be a seam with one user.

## Risks / Trade-offs

- A future Git that no longer rewrites a racily clean index from `status` would fail the helper's
  inode assertion with its own message, not as a silent pass.
- The helper sets `GIT_OPTIONAL_LOCKS=1` for its one `git status`, so an ambient
  `GIT_OPTIONAL_LOCKS=0` no longer fails the two tests; the product's own Git calls keep `0`.
