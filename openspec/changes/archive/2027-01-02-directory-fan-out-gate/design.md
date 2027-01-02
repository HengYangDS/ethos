# Design

## Context

The repository-paradigm report (`src/ethos/repository/paradigm/report.py`) evaluates every
obligation over one repository's tracked paths; `ethos status`, `ethos prove`, `ethos audit` and
prewrite admission all read it. Parameters live in `paradigm.toml` `[[parameter]]` rows and a
repository declares its own value in `.ethos/rules.toml` `[paradigm.<group>]`. The
`reporting` list names obligations that report without blocking; DR-0027 fixes the order that a
new structure rule reports first and refuses one release after the report.

## Goals / Non-Goals

- Goal: every authored directory over the declared ceiling is reported with its count, the
  ceiling and a repair that asks for a split by capability into subdirectories.
- Goal: the ceiling is one declared parameter, so a repository can tighten it or raise it with a
  reason within the bound, by the rule the other parameters follow.
- Non-goal: moving files in any repository. The repair is named, not applied.
- Non-goal: a test-mirror obligation. A test module imports modules of several packages
  (`tests/architecture/` imports adapters and repository alike), so a directory derived from
  imports would misreport cross-package tests; the repair names the split, and a repository
  mirrors its source packages where it can.
- Non-goal: an obligation separating data carriers from code. Configuration carriers such as
  TOML sit beside the modules that own them, and fixture directories hold both by design.

## Decisions

### One obligation over the tracked path set

`directory_fan_out_gaps` in `src/ethos/repository/paradigm/structure.py` counts authored tracked
paths by their parent directory. It reads no file content and adds no walk. The report calls it
beside `code_size_gaps`, with the same `tracked - received` set.

### What is not counted

A path is counted only when it is authored and not under an exemption:

- received paths, which Git attributes mark `linguist-vendored` or `linguist-generated`;
- an effective record root: the paradigm's `immutable_roots` and the profile's declared
  `record_roots`, the same set redaction and the marker verifier read;
- a retained root: the paradigm's `retained_roots`.

A record root is a ledger of captured records, not a navigation unit of authored files, so the
ceiling does not apply to it. An invalid profile leaves the declared record roots unknown; the
paradigm's immutable roots still exempt, as `positive_contract._history` reads it.

### The parameter and the repair

`[[parameter]] group = "structure" key = "directory_files" default = 50 unit = "files"
bound = 200`. A repository may declare a lower value, or a higher one with its reason in
`[paradigm.structure.reasons]`. The repair is `split <dir> by capability into subdirectories,
each holding at most <ceiling> files`. The gap's obligation is `directory-fan-out`; the gap code
is `repository_paradigm_directory_fan_out:<dir>`.

### Report first, refuse later

`directory-fan-out` enters the paradigm's `reporting` list. Its gaps are named under the reported
gaps with their repair, and `ethos prove` passes while they remain; a release after the one that
reported it removes the obligation from that list and the same gaps become required.

## Risks / Trade-offs

- The default of 50 flags only directories that already read as a dump; a directory of 40 files
  is not reported. A repository that needs more declares its reason.
- Data directories that are not record roots count toward the ceiling until the repository
  declares them in its profile's `record_roots`, which is the existing declaration for captured
  material.
