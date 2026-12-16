# Tasks

## 1. Records

- [ ] 1.1 Repair DR-0045 with the facts read at `bb8909077`: `release-age-readers` has landed; the
      archived and open Changes of `lane-write-lease-holder` are stated; the 2026-12-13 reading is
      replaced by the fresh reading of the lane's added tests. Done when DR-0045 names no lane as
      unmeasured and no helper repair as unproved, and its removal figures match the design.
- [ ] 1.2 Repair the archived `test-budget-step-130` Change's proposal, design and tasks with the
      same facts and the fresh reading, and remove the prototype figure given to the wrong lane.
      Done when `openspec validate --strict`, Prettier and Vale accept the files.
- [ ] 1.3 Add one `Changed` line under `[Unreleased]` in `CHANGELOG.md`: the test ceiling moves
      from 120,000 to 130,000 line-equivalents, and a governed repository observes neither number.
      Done when Prettier and Vale accept `CHANGELOG.md`.

## 2. Lane only

- [ ] 2.1 Pass the pre-check at the committed head. Done when the lane's pre-check passes with no
      finding.
- [ ] 2.2 Pass readiness at the committed head. Done when `ethos prove --readiness --execute`
      passes.

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing admits
  it. It is no task box: a box that only the proof can tick would keep the Change from its archive.
- `lane-write-lease-holder` refreshes onto the landed record repair.
