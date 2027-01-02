# Proposal

## Why

An independent review of `directory-fan-out-gate` (landed as `49ec1cb5b`) found that the
repair never names the directory's file count, although the requirement and the scenario say the
report names it; that the decision records' home exemption is in the check but not in the
specification the change updated; that the repository root's carrier `.` reads oddly in a
repair; and that an invalid profile still exempts the default `docs/decisions/` path.

## What Changes

- The repair states the directory's count, and names the repository root in words when the
  carrier is `.`.
- The decision records' home exemption is stated in the specification requirement and its
  scenario.
- An invalid profile exempts no declared record root and no decisions home, as its docstring
  already said.
- The tests assert the count in the repair and cover the repository root and the invalid
  profile.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: the fan-out requirement states the count in the repair and the
  decisions-home exemption; a repository root carrier is named in words.

## Impact

- Affected code: `src/ethos/repository/paradigm/structure.py`, its test, and the
  repository-paradigm specification.
- Affected results: reported `directory-fan-out` gaps gain the count in their repair. No API,
  schema or dependency changes.
