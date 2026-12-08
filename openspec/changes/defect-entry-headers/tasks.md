# Tasks

## 1. Entries

- [ ] 1.1 Add the five entries `archived-change-edit-not-refused`,
      `artifact-retention-stated-twice`, `forge-protection-not-read`,
      `report-reader-opens-any-tracked-file` and `yaml-read-without-a-length-bound` under
      `defects/` in the `+++` form. Done when each parses with the four fields and its `since` tag
      resolves.
- [ ] 1.2 Convert every header under `defects/` to YAML front matter by script, in one commit.
      Done when 84 entries read back equal to their TOML tables, no header line passes 100 columns,
      every body is byte-identical to its parent commit's, and Prettier and the documentation gates
      pass on the head.
- [ ] 1.3 Add the changelog line (`CHANGELOG.md`, Changed). Done when the documentation gates pass
      on the head.
