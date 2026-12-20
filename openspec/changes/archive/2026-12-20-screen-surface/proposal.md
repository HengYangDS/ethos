# Proposal

## Why

The owner directed on 2026-12-19 (R-65) that every governed repository with screen output present
one standard: a human frame and a JSON document for a person and a program, with aigw-cli's
terminal renderer as the reference and openai-responses-proxy's compact one-line JSON as the bad
example;
that logging follow best practice; and that the shared constraint sink into the base as a
mechanism. The owner confirmed the design and its recommendations on 2026-12-20.

Measured on 2026-12-19 (inventory at `build/runtime/work/ux-conformance/inventory-20261219.md`):
of seventeen governed repositories, twelve carry CLI source; their output modules are ad hoc. The
proxy prints compact JSON to both stdout and stderr; ETHOS itself prints compact JSON to stdout in
two `tools/ci` scripts and writes to stderr from thirteen files under `tools/ci` beside a
presentation module. No shipped owner states the standard or finds the files that bypass their
presentation module.

## What Changes

- The product design contract states the standard once, as the new section `Screen Surface`: one
  result value rendered twice by the program's presentation module, the human frame and the
  machine document; the document's header and indentation; the log form and its stream; and the
  exit status. Its anchor `screen-surface` joins the design owner's required anchors.
- A repository profile declares its screen surface as `[screen] modules`: the exact tracked files or
  directory roots that may write standard output or standard error.
- The repository paradigm gains two obligations, both reporting and not blocking:
  `screen-output` for a standard-output write outside the declared modules or any compact JSON
  document on standard output, and `structured-logging` for a standard-error write outside them.
  A declaration entry that names no tracked path is reported on `.ethos/profile.toml`.
- The Python, Go, JavaScript, TypeScript, JSX, TSX and Rust language rows declare the write and
  compact-JSON forms that the scan reads; comments and string literals are blanked before the
  forms match, so an embedded script is no gap.
- The guidance that `ethos status` reports names the section and the reference implementation for
  a repository that sees either gap.
- ETHOS's own declaration and compact-JSON repair follow in the next Change
  `screen-surface-ethos`: the installed hook runtime validates `.ethos/profile.toml` with the
  profile model of accepted dev, which refuses `[screen]` until this Change's model is the
  accepted runtime.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: a requirement for the declared screen surface and the two reporting
  obligations that read it.

## Impact

- `docs/governance/product-design-contract.md`: the `Screen Surface` section.
- `src/ethos/contracts/paradigm/paradigm.toml`: the two reporting entries, the anchor and the
  language-row forms.
- `src/ethos/repository/profile.py`: the optional `[screen]` section.
- `src/ethos/repository/paradigm/screen_output.py` (new): the declaration read and both gap
  producers, wired into the paradigm report.
- `src/ethos/resources/skills/ethos-repository-work/SKILL.md`: the guidance line.
- Follow-up Change `screen-surface-ethos`: ETHOS's `[screen] modules` in `.ethos/profile.toml`,
  the two `tools/ci` scripts and the six Node gate helpers that print compact JSON on standard
  output.
- Every governed repository sees reported gaps once it selects the release that carries this
  Change; nothing blocks. Arming either obligation and the per-repository repairs are out of scope.
