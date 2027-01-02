# Tasks

## 1. The directory fan-out obligation

- [x] 1.1 Report every authored directory whose direct tracked files exceed the declared ceiling, with its count, the ceiling and the split repair, and verify the structure test shows a flat directory as a reported gap.
- [x] 1.2 Leave received paths, effective record roots and retained roots uncounted, and verify the structure test shows each exemption.
- [x] 1.3 Declare `structure.directory_files` (default 50, bound 200) and the `files` unit, and verify a repository value is read from `[paradigm.structure]` and a higher one needs its reason.
- [x] 1.4 Add `directory-fan-out` to the paradigm's reporting list and amend the product-layout requirement, and verify `ethos status --json` passes while naming a flat directory under its reported gaps.

## 2. Documentation

- [x] 2.1 Validate the Change with `openspec validate directory-fan-out-gate --strict` and verify no warning remains.

## Workflow follow-up

- Prove the exact head through the host's queue and land it through the candidate and accepted
  path.
- Publish the landed accepted and release branches to both peers.
- Archive the Change after acceptance, moving any durable ruling to its owner.
