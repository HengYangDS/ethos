# Tasks

## 1. Repaired entries leave

- [x] 1.1 Delete the 16 entries under `defects/` with `state = "closed"` and `fixed_in` set, after
      reading each one's closing commit inside its tag. Done when no kept entry has a `fixed_in`
      value and each deleted entry's closing commit is an ancestor of the tag it named.
- [x] 1.2 Remove the `fixed_in` line from the 79 kept entries and name the release after
      0.2.0-beta.14 in `forge-accepted-history-with-foreign-unsigned-commits`. Done when every kept
      entry parses with the four fields and the documentation gates pass on the head.
- [x] 1.3 Add the changelog line (`CHANGELOG.md`, Removed). Done when the documentation gates pass
      on the head.
