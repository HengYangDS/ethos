# Tasks

## 1. Step and record

- [x] 1.1 Set the test ceiling to 120,000 in `.config/checks/format-selection/policy.toml`. Done
      when the source-budget measure reads the `python_tests` ceiling back as 120000 at this head.
- [x] 1.2 Record the necessity review in DR-0039 in the decision-record form of the Docs Registry,
      mark DR-0033 in its front matter and at its step and its revisit point, index the record in
      `docs/decisions/README.md`, and mark DR-0033's row. Done when the decision registry reports
      no gap and Prettier and Vale accept the records, the index and this Change.

## 2. Lane only

- [x] 2.1 Measure the three ceilings at the lane head. Done when the design's table states the
      reading with its commit and day, and DR-0039's figures match it.
- [x] 2.2 Pass the source-budget gate with the new ceiling. Done when the lane's report gives the
      verdict pass, with no gap, for the readings of task 2.1.
- [x] 2.3 Pass the pre-check and readiness at the committed head. Done when each passes.

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing admits
  it. It is no task box: a box that only the proof can tick would keep the Change from its archive.
- The lane `peer-accepted-history` renumbers its record from 0039 to the next free number when it
  lands, by the Docs Registry's rule for two lanes that took one number.
