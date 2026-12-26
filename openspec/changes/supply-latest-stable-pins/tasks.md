# Tasks

## 1. Pins and lock

- [x] 1.1 Move the 8 exact Mise pins in `.config/mise/config.toml` and the `jdx/mise-action`
      pin in `.config/ci/verification.cue` to the versions in the proposal. Done when the
      prewrite passes and the review chain covers the committed change. Committed 41581210e;
      the two `uv>=` floors in `pyproject.toml` rose to 0.14.0 and `uv.lock` followed (only uv
      moves).
- [x] 1.2 Regenerate `.config/mise/mise.lock` with Mise's own lock step at the new pins, and
      regenerate any generated file that copies a moved pin. Done when the diff of the lock
      holds only the moved tools and the generated files match their owner's output.
      `mise lock --bump` wrote the lock; `lane project` re-rendered the two projections;
      the supply image dispatch 51933991147 on the proposal ref is bound at b83c9a320 (digest
      sha256:e155c737…).
- [x] 1.3 Pass the full precheck at the committed head. Done when the precheck passes with no
      finding, or a pin whose move adds a new gap is split out per the design's decision 3.
      Precheck sup-pc4 passed at 4233d02bd (tree b55a83ed) with 0 findings: 582 of 582 test
      files, 11552 passed, 1 skipped, 1 xfailed.

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing
  admits it. It is no task box: a box that only the proof can tick would keep the Change from
  its archive.
