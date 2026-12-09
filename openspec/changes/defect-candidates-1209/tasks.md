# Tasks

## 1. Entries

- [x] 1.1 Add the fifteen entries named in proposal.md under `defects/`. Done when the 99 entries
      parse with the four fields, every `since` tag resolves and no line passes 100 columns. Done:
      `d29f96c63`, corrected after two cold reads in `28b5445ec`; 99 entries parse, none malformed,
      every `since` tag resolves, and no line of the fifteen passes 100 columns.
- [x] 1.2 Name Keep a Changelog without a version in the changelog-grammar comment of
      `src/ethos/contracts/paradigm/paradigm.toml`. Done when no ETHOS statement under `src` names
      a Keep a Changelog version. Done: `abc39cc60`; no file under `src` names one.
- [x] 1.3 Add the changelog line (`CHANGELOG.md`, Changed). Done when the documentation gates pass
      on the head. Done: `b088ffea9`, reworded in `28b5445ec`; the static pre-check (Prettier, Vale,
      Markdown spacing and the defect entries) passes on `28b5445ec`.
