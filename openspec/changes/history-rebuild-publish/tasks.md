## 1. Read

- [x] 1.1 Let a moved tag find its original's release record by the pairs. Done when the tag
      publishes on the original qualification, and readiness refuses a maintenance release's tag
      with a gap that points to `retire`.
- [x] 1.2 Read old records from the originals once they were collected. Done when a tag and a branch
      publish, and an archived Change resolves, after `reflog expire` and `gc --prune=now`.

## 2. Publish

- [x] 2.1 Add `ethos publish --rebuild <record>` with its preview and apply. Done when two empty
      peers receive the tag and then both branches, a run stopped after the first step continues,
      and a further run sends nothing.
- [x] 2.2 Refuse a peer that holds anything else. Done when the batch, a publication of one ref and
      the pre-push hook refuse a peer that holds originals, and no peer changes.

## 3. Keep

- [x] 3.1 Hold the manual start in the shared CI model. Done when a test on both rendered files
      fails without it.
- [x] 3.2 Describe the command and the run on the forges. Done when the reference pages and the
      changelog name them.

## 4. Close

- [ ] 4.1 Publish a rebuilt copy of an adopter into two bare repositories. Done when every ref reads
      back equal and the time is recorded with the Change's review.
