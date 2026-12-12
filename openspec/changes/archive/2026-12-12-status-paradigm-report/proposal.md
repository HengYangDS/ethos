## Why

`ethos status` is the reader every agent and the owner open first, and it evaluates workspace
authority, validation, the hook runtime and commit policy — but not the repository paradigm. A
governed repository can therefore fail paradigm conformance while `status` reports a pass, so the
conformance verdict has no observation point at the command people actually read. The paradigm
report itself costs 2.5 s on ETHOS's own tree, because the code ceiling tokenizes every tracked
file of a registry language; `status` cannot carry that cost.

## What Changes

- `ethos status` evaluates the repository paradigm when the repository has a valid profile, and
  carries the report's verdict, required gaps, reported gaps and next action in its `data`.
  Required gaps join `required_gaps` and the verdict; reported gaps join neither, as the paradigm
  already declares.
- The per-file code ceiling decides from physical lines first, so only a file that can exceed the
  ceiling is measured. A file the measure cannot read or parse is still reported, at any size.
- No obligation is added, none is armed, and no tree that passes the paradigm changes its verdict:
  every stream that already evaluates the paradigm does so unchanged.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: the conformance verdict is reported by `ethos status`, and its required
  gaps block there while its reported gaps do not.

## Impact

`src/ethos/application/inspection.py` gains the paradigm report in its status payload;
`src/ethos/repository/paradigm/size.py` gains the physical-line short-circuit; new and existing
regressions under `tests/unit/application/` and `tests/unit/repository/`. Adopters see the new
payload only where their profile is valid; a plain Git checkout is not evaluated. No requirement
outside `repository-paradigm` changes, and `prove`, `land`, `publish`, prewrite and `status`'s
other gaps keep their current owners.
