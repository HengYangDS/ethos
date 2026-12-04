# Tasks

## 1. Step and record

- [ ] 1.1 Set the test ceiling to 120,000 in `.config/checks/format-selection/policy.toml`, and
      read the enforced ceilings back. Done when the source-budget measure reports `python_tests`
      120000 with no gap at this head.
- [ ] 1.2 Record the necessity review in DR-0040 in the form, mark DR-0033, index the record in
      `docs/decisions/README.md`, and mark DR-0033's row. Done when the decision registry reports
      no gap and Prettier and Vale accept the records, the index and this Change.

## 2. Lane only

- [ ] 2.1 Measure the three ceilings at the lane head. Done when the reading states them and
      DR-0040's figures match it or are corrected to it.
- [ ] 2.2 Pass the source-budget gate with the new ceiling. Done when the lane's report passes
      with no gap.
- [ ] 2.3 Pass the pre-check and readiness at the committed head. Done when each passes.
- [ ] 2.4 Queue the full proof at the committed head under one host ticket and record its result.
      Done when the proof passes.
