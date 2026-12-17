# Tasks

## 1. Record and index

- [ ] 1.1 Write DR-0048 in the decision-record form of the Docs Registry: the 12-18 reading, the
      ground to stay, the eight rows that leave with each one's ground and what 0.2.0 lacks
      without it, the protection named, and the boundary. Done when the decision registry reports
      no gap for the record, and Prettier and Vale accept it.
- [ ] 1.2 Mark DR-0029 in its front matter (`updated_by`) and at its slip-rule paragraph, so the
      cut is readable from the record it succeeds. Done when the registry reports no gap for
      DR-0029.
- [ ] 1.3 Add DR-0048's row to `docs/decisions/README.md` and mark DR-0029's row. Done when the
      index lists both with their states.

## 2. Acceptance

- [ ] 2.1 Run the repository's light checks on the committed head. Done when formatting, lint, the
      structure and specification gates and `openspec validate release-gate-cut-1218` pass.

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing admits
  it. It is no task box: a box that only the proof can tick would keep the Change from its archive.
- After DR-0048 is on `dev`, the weekly page's `LEFT` table carries the eight rows that leave, each
  with its record line, so a reading of the gate agrees with the record. The table admits a row
  only when its record's line is on `dev`, so this follows the landing. Done when `rows.py` at
  `dev` reports the gate at 23 rows with 2 left, and the reading is saved beside the others.
- The Change archives before the next release's cut, and `beta-17`'s due file cites it rather than
  repeating the cut.
