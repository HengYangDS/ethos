# Design

## Context

See the [proposal](proposal.md). The model review of `test-budget-step-130`, read over
`d4adff34a..bb8624e18` (record `proof/review-d4adff34a-bb8624e18.json`, five comments), found
the record behind the step partly inaccurate and its removal evidence out of date. This Change
repairs the records; the decision, the ceiling and the policy file stay as they are.

Read from the tree on 2026-12-16:

- `release-age-readers` is archived (`2026-12-13-release-age-readers`), and its merge `727845e74`
  of 2026-12-14 is an ancestor of `d4adff34a`. Its tests lie inside the 121,710 reading at `dev`;
  the lane does not come after `lane-write-lease-holder`.
- At `bb8909077`, the archived Changes of `lane-write-lease-holder` are
  `2026-12-14-lane-write-lease-holder`, archived at `25e1e2680`, and
  `2026-12-16-lane-review-findings-repair`, archived at `bb8909077` itself.
  `repeated-test-helper-repair` is open at that head, and its commit `de24f1845` of 2026-12-16
  18:38:26 is an ancestor of `bb8909077` after `25e1e2680`. Its five test files measure 1,272 to
  1,270 effective lines, so the 125,477 reading already includes it; it is neither an unproved
  credit nor a change that could land later and shrink the need.
- The lane cut its redundant tests at `ed383627d` of 2026-12-16 18:37:40, before `25e1e2680`; its
  twelve test files measure 3,481 to 3,249 effective lines.
- DR-0045 counted DR-0043's reading of the lane's tests at `2721e65c2` of 2026-12-13, when the
  lane added 1,547 line-equivalents. `2721e65c2` is not an ancestor of `bb8909077` (their
  merge-base is `9eab17bf2`), and at `bb8909077` the lane adds 3,767 line-equivalents over
  `d4adff34a`.
- A fresh read-only reading on 2026-12-16 of the tests the lane adds at `bb8909077` relative to
  `d4adff34a` gives 257 effective lines rated likely: 212 in repeated calls, repeated blocks and
  same-shape parametrizations, and 45 in over-wrapping alone; and 104 more rated possible.
  Effective lines and line-equivalents are different measures of similar size. Over-wrapping is
  layout alone, and the budget's measure is layout-invariant (DR-0019), so re-wrapping returns
  nothing on line-equivalents. Counted whole, 257 and 104 give 361; with the scan of the rest of
  the suite at `2721e65c2`, about 20 lines, 381, still below the 477 by which the lane is over.
- The repository's rule that refuses two test helpers with the same function body
  (`tests/architecture/test_parallel_implementations.py`) reports 4 passed at `bb8909077`; the
  copies it had found are merged by `de24f1845` and lie inside the fresh reading.
- CHANGELOG last states a test ceiling under 0.2.0-beta.14, 120,000. Neither the step to 125,000
  nor this one is recorded. The shipped policy file (`pyproject.toml` maps it to
  `ethos/resources/.config/checks/format-selection/policy.toml`) travels with the product, and a
  governed repository reads the policy file of its own tree.

## Goals / Non-Goals

Goals:

- The records state what the tree measures: DR-0045, the archived `test-budget-step-130` Change's
  proposal, design and tasks, and one `Changed` line in `CHANGELOG.md` under `[Unreleased]`.

Non-Goals:

- The decision, the ceiling and the policy file. No number moves.
- Cutting the tests the reading names. A cut is a Change with an owner of its own.

## Decisions

1. **The fresh reading replaces the old one rather than adding to it.**
   - **Rests on:** DR-0043's reading was taken at `2721e65c2`; the lane cut 232 effective lines at
     `ed383627d` and added tests after it; the fresh reading describes the tree that is admitted,
     `bb8909077`.
   - **Chosen because:** two readings of different trees cannot be summed, and the fresh reading
     counted whole still returns less than the need.
   - **Applies to:** the removal section of DR-0045 and the design of the archived Change.
2. **Each lane and Change is named as the tree shows it.**
   - **Rests on:** the ancestry, archive and measurement readings above.
   - **Chosen because:** `release-age-readers` has landed, and `repeated-test-helper-repair` is
     open with its commit inside the measured tree; neither waits after the lane nor adds an
     unmeasured need.
3. **The move from 120,000 to 130,000 is recorded under `[Unreleased]`.**
   - **Rests on:** 0.2.0-beta.12 and 0.2.0-beta.14 each carry one `Changed` line for their step;
     0.2.0-beta.15 and `[Unreleased]` carry none for 125,000 or 130,000.
   - **Chosen because:** a reader of the changelog learns the shipped default; the line states the
     new ceiling and that a governed repository observes neither number.
   - **Applies to:** one line in `CHANGELOG.md`.
4. **A Change of its own owns the edit.**
   - **Rests on:** the archived `test-budget-step-130` Change's material scope lists only its own
     paths, and the prewrite decision refuses `CHANGELOG.md` under it.
   - **Chosen because:** an open Change can hold the material the repair touches, and the archived
     Change stays attested to its archive.

## Risks / Trade-offs

- The reading is in effective lines and the ceiling in line-equivalents; counted whole it is
  generous to removal, and the conclusion holds under both measures.
- For the rest of the suite the record still rests on the 2026-12-13 scan, which was not read
  again.

## Migration Plan

None: records and a changelog line only; no product, tool or test code changes.

## Open Questions

None.
