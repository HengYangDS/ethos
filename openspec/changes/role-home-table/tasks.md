# Tasks

## 1. Declaration

- [ ] 1.1 Declare `role_home` and `companion_roles` in the `[documents]` table of
      `src/ethos/contracts/paradigm/paradigm.toml`, with their fields and the rule that keeps them
      one partition of the declared roles in `declaration.py`. Done when the packaged paradigm
      loads and a test reads the table back.
- [ ] 1.2 Test the refusals in `tests/unit/contracts/test_repository_paradigm.py`: a role in
      neither declaration, a role in both, and a home outside the seven. Done when each fails to
      load.

## 2. Text

- [ ] 2.1 State the table's principle in the Docs Registry's section "Page State, Role Homes And
      Language Variants", point DR-0042's consequence to the declaration, and add a CHANGELOG
      entry. Done when Prettier, Vale and the docs registry accept the pages.

## 3. Lane only

- [ ] 3.1 Pass the architecture tests, the focused tests and the fast gates at the committed head.
      Done when each passes.
- [ ] 3.2 Answer every comment of the model review of the lane's code. Done when the review chain
      accepts the head.

## Workflow follow-up

- C5, which marks the superseded decision records, joins this lane as its own Change after
  `decision-record-statuses` lands, so one full proof covers both.
- The lane's full proof runs on the archived head, alone in its host ticket.
- The sessions of dmgr, openai-responses-proxy and aigw-cli learn where the table lives.
