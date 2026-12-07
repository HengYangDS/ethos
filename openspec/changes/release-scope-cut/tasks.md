# Tasks

## 1. Record and index

- [x] 1.1 Write DR-0040 in the decision-record form of the Docs Registry: the readings that force
      the cut, the grounds to stay, the eleven rows that stay with the ground each stands on, the
      ten that leave by the route each takes and what 0.2.0 lacks without it, the 12-05 line for
      `status-names-the-way-in`, and the boundary. Done when the decision registry reports no gap
      for the record, and Prettier and Vale accept it.
- [x] 1.2 Mark DR-0029 in its front matter (`updated_by`) and at its scope paragraph, so the cut is
      readable from the record it succeeds. Done when the registry reports no gap for DR-0029.
- [x] 1.3 Add DR-0040's row to `docs/decisions/README.md` and mark DR-0029's row. Done when the
      index lists both with their states.

## 2. The readings' carrier

- [ ] 2.1 After DR-0040 is on `dev`, make the weekly page's `LEFT` table carry
      `status-names-the-way-in` and the ten rows that leave, each with its record line, so a reading
      of the gate agrees with the record. The table admits a row only when its record's line is on
      `dev`, so this follows the landing. Done when `rows.py` at `dev` reports the gate at 31 rows
      with 11 left, and the reading is saved beside the others.

## 3. Acceptance

- [x] 3.1 Run the repository's light checks on the committed head. Done when formatting, lint, the
      structure and specification gates and `openspec validate release-scope-cut` pass.

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing admits
  it. It is no task box: a box that only the proof can tick would keep the Change from its archive.
- The Change archives before the next release's cut, and `beta-15`'s due file cites it rather than
  repeating the cut.
