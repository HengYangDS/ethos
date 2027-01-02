# Proposal

## Why

No obligation bounds how many files a directory holds directly. The paradigm's "Product layout
remains repository-owned" requirement left source trees, test organization and content to the
repository, and nothing measured a flat directory: a `tests/` directory holding 139 files, an
acceptance package holding 103 and a shared renderer directory holding 40 all pass every gate.
A reader, human or agent, cannot tell from such a directory which capability a file belongs to,
and a change touches files scattered by name instead of by owner. A structural rule that forbids
flat directories and asks for semantic subdirectories has to be measurable and shared by every
governed repository, which makes it the paradigm's obligation.

## What Changes

- The repository paradigm gains one obligation, `directory-fan-out`. Every authored directory
  SHALL hold at most `structure.directory_files` tracked files directly. Files under received
  paths (vendored or generated), under an effective record root and under a retained root are
  not counted. A gap names the directory, its count and the ceiling, and asks for a split by
  capability into subdirectories.
- A new parameter `structure.directory_files` declares the ceiling: default 50 files, bound 200.
  A repository binding may declare a lower value, or a higher one with its reason, in
  `.ethos/rules.toml` `[paradigm.structure]`, by the rule every parameter already follows.
- The obligation reports before it refuses, as every obligation shipped after beta.10 does: its
  gaps are named under the reported gaps and change no verdict in this release.
- The "Product layout remains repository-owned" requirement says the paradigm still prescribes no
  product or domain structure, and names the directory fan-out bound as the one shared limit it
  places on a directory.

Not breaking: no repository's verdict changes when the check lands, and a flat directory appears
as a reported gap with its repair.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: the paradigm declares the directory fan-out bound, its parameter, its
  exemptions and the obligation that reports a directory over it.

## Impact

- Affected code: `src/ethos/contracts/paradigm/paradigm.toml` (the `reporting` list and the
  `structure` parameter), `src/ethos/contracts/paradigm/declaration.py` (the `files` unit),
  `src/ethos/repository/paradigm/structure.py` (new), `src/ethos/repository/paradigm/report.py`
  (one call), and the repository-paradigm specification.
- Affected results: `ethos status`, `ethos prove` and `ethos audit` reports for every governed
  repository gain one reported gap per directory over the ceiling. No API, schema or dependency
  changes.
- Out of scope: moving files in any repository; a test-directory-to-source-directory mirror
  obligation (a test module imports modules of several packages, so its directory cannot be
  derived from its imports without misreporting cross-package tests); and an obligation
  separating data carriers from code (configuration carriers such as TOML legitimately sit beside
  the modules that own them).
