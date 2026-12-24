## 1. Make room

- [x] 1.1 Retire the repair of the tip alone. Done when `--corrections` is required,
      `--replacement` and `create_signed_replacement` are gone, a `resign` correction covers their
      tests, and the reader of a record without corrections is gone.
- [x] 1.2 Move the readers of a repair out of `commit/signature.py` into a module of their own.
      Done when both files are below 400 effective lines and no behavior changes.

## 2. Rewrite and prove

- [x] 2.1 Transform every affected object in readiness. Done when readiness refuses what the
      transform would refuse in a blob, a message or a tag, and still writes nothing.
- [x] 2.2 Keep the originals. Done when the bundle's restore becomes the owner-only side
      repository with one ref for each declared old value, survives `gc` on both sides, and a
      wrong key or count leaves no record and no side repository.
- [x] 2.3 Rewrite, sign and prove. Done when parents, dates, authors and committers are kept byte
      for byte; digests and quoted commit and tag IDs follow; a quote of a commit on a parallel
      line is mapped; a match of an object's own descendant is kept and counted; the content
      equals what readiness computed; and each failed proof leaves every ref where it stood.

## 3. Move and undo

- [x] 3.1 Move branches, tags and retired refs in one effect and synchronize their worktrees. Done
      when a tag whose profile today's reader refuses moves, the identity is read from the
      resulting accepted head only, the hook admits exactly the recorded moves, and a killed run
      continues from each step without signing twice.
- [x] 3.2 Undo it. Done when `--rollback` restores every declared old value in one recorded
      effect, also after `gc`; refuses when a ref left its rebuilt value or a peer its declared
      state; and the rebuild then reads as undone, also after the next set update.

## 4. Read it

- [x] 4.1 Verify a rebuild without the key, once for each process. Done when verification passes
      after `reflog expire` and `gc`, a changed parent, author or undeclared object refuses, a
      gained alternates file refuses, and absent originals answer `unknown`.
- [x] 4.2 Read the pairs in every local reader. Done when accepted provenance, the integration
      baseline, superseded history, the archive's provenance, `lane restore-accepted` and a later
      `--corrections` run each pass a test on a rebuilt history.

## 5. Close

- [x] 5.1 Record the decision that refines DR-0024 and update the command reference.
- [x] 5.2 Pass the precheck and the impacted tests at the committed head, and measure the budget
      that is left for the next Change.
