# Tasks

## 1. Entries

- [x] 1.1 Add the five entries `archived-change-edit-not-refused`,
      `artifact-retention-stated-twice`, `forge-protection-not-read`,
      `report-reader-opens-any-tracked-file` and `yaml-read-without-a-length-bound` under
      `defects/` in the `+++` form. Done when each parses with the four fields and its `since` tag
      resolves. Done: `404fd16be`; 84 entries parse, none malformed, every `since` tag resolves.
- [x] 1.2 Convert every header under `defects/` to YAML front matter by script, in one commit.
      Done when 84 entries read back equal to their TOML tables, no header line passes 100 columns,
      every body is byte-identical to its parent commit's, and Prettier and the documentation gates
      pass on the head. Done: `215db7dbb`; 84 read back equal, 47 with a folded value, no header
      line over 100 columns, 84 bodies identical; Prettier passed on the 84 files at that commit,
      and the readiness tier (28 gates, the documentation gates among them) on the lane head.
- [x] 1.3 Add the changelog line (`CHANGELOG.md`, Changed). Done when the documentation gates pass
      on the head. Done: `716aa718f`; the readiness tier (28 gates) passes on the lane head.
