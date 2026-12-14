# Tasks

## 1. Declaration

- [x] 1.1 Declare `role_home` and `attached_roles` in the `[documents]` table of
      `src/ethos/contracts/paradigm/paradigm.toml`, with their fields and the rule that keeps them
      one partition of the declared roles over the seven homes in `declaration.py`, and register
      `paradigm_role_place_invalid` in `gaps.toml`. Done when the packaged paradigm loads and a
      test reads the table back.
- [x] 1.2 Test the refusals in `tests/unit/contracts/test_repository_paradigm.py`: a role in neither
      declaration, a role in both, a role attached twice, an empty or absent table, a home outside
      the seven, a home with no role, and a role that is not declared given a home or attached. Done
      when each fails to load with the code.

## 2. Text

- [x] 2.1 Write DR-0044, which updates DR-0042, mark DR-0042's two passages and index both; state
      the table's principle in the Docs Registry's section "Page State, Role Homes And Language
      Variants"; add a CHANGELOG entry. Done when Prettier, Vale and the docs registry accept the
      pages.

## 3. Lane only

- [x] 3.1 Pass the architecture tests, the focused tests and the fast gates at the committed head.
      Done when each passes.
- [x] 3.2 Answer every comment of the model review of the lane's code. Done when the review chain
      accepts the head.

## Workflow follow-up

- C5, which marks the superseded decision records, joins this lane as its own Change after
  `decision-record-statuses` lands, so one full proof covers both.
- The lane's full proof runs on the archived head, alone in its host ticket.
- The sessions of dmgr, openai-responses-proxy and aigw-cli learn where the table lives.
