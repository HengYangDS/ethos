# Tasks

## 1. Decide the six gaps at the cut after 0.2.0

- [x] 1.1 Re-read the six gaps against the current dev and write into `design.md` who owns
      each one: this row, `guest-pipeline-admission`, `release-copies-run` or `forge-command`.
      Verify: every gap names its owner and the Change that carries it.
- [x] 1.2 Write the decisions of `design.md`: the order, the admission job and its attempt
      bound, publication under one ticket, `main` after `dev`'s admission, and where a lane's
      evidence goes. Verify: every decision names its alternative and the reading it rests on.
- [x] 1.3 State in the proposal rules of `openspec/config.yaml` that a proposal alone is a waiting
      Change and that a full proof needs the rest: the first proof of this Change was refused for
      it on 2026-12-17.
      Verify: `openspec instructions proposal` returns the rule.
