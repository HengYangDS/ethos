# Design

## Context

See `proposal.md` — Why. The reader Change `screen-surface` (archived at `10b752edb`) owns the
standard, the declaration and the two obligations. This Change only declares ETHOS's surface and
indents the JSON documents its helpers print. ETHOS's CLI already renders through
`src/ethos/surface/cli/output.py`; the gaps it reports are the modules that write to the screen
without a declaration and the compact JSON printed outside a presentation module.

## Goals / Non-Goals

**Goals:**

- ETHOS's paradigm report names neither `screen-output` nor `structured-logging` for ETHOS itself.
- Every declared module writes the intended stream; every JSON document on standard output is
  indented.

**Non-Goals:**

- Arming either obligation in `paradigm.toml`; the freeze keeps them reporting.
- Changing the human frame, the log form or the CLI's output module.
- Editing another governed repository.

## Decisions

### The declaration lists the exact files the scan names

`[screen] modules` in `.ethos/profile.toml` lists the 25 tracked files the scan reported on
`10b752edb`: the CLI output, entry and reference modules, the stderr event modules (hook protocol,
host admission, proof operation, native supply materialization, Nox), the `tools/ci` CLI
modules, and the Node gate helpers. Exact paths, no directory roots: the positive contract names
the set that may write to the screen, and a new module that writes reports a gap until it joins.
The list is re-read from the scan on the lane's refreshed head before it is written, because the
base lacks the reader's model until `screen-surface` lands.

### Compact JSON is indented at its producer

The scan reports a compact JSON document on standard output even inside a declared module: the
presentation module is the one place that must emit the indented document. So the repair is at
each producer, not a declaration hiding it:

- `tools/ci/dependency_audit.py` lines 262 and 348: `json.dumps(..., indent=2, sort_keys=True)`;
  the file writer at line 234 already indents.
- `tools/ci/delivery/acceptance/mcp.py` line 491: `json.dumps(..., indent=2, sort_keys=True)`.
- `tools/ci/ci_projection.py` lines 96 and 131: `json.dumps(..., indent=2)`; the scan reports this
  file's compact JSON once but both writes print a document.
- `src/ethos/adapters/gates/javascript/analysis.mjs` (line 39), `javascript/selection.mjs` (line
  21), `prettier-ignored.mjs` (line 21), `provenance/archive.mjs` (lines 241 and 270),
  `src/ethos/adapters/openspec/configuration.mjs` (line 200) and `relocation.mjs` (line 201):
  `JSON.stringify(x, null, 2)`. The `JSON.stringify` at `configuration.mjs` line 192 is fed to
  the digest, not printed, and stays unchanged. `selection.mjs` assigns the document to a named
  `selected` variable and writes `JSON.stringify(selected, null, 2)` on one line: the scan reads
  its forms line by line, so a `JSON.stringify(` whose argument begins on a later line still
  reports a compact document even when a third argument is present.

Callers read these documents with `json.loads` or `JSON.parse`, and the Node tests compare parsed
values (`JSON.parse(stdout)` or `assert.deepEqual`), so whitespace changes nothing they read;
`JSON.stringify([], null, 2)` is still `"[]"`. The stderr line of `archive.mjs` stays in its
declared module. Considered:

| Approach                                         | Compact document repaired | Reason                                                                 |
| ------------------------------------------------ | ------------------------- | ---------------------------------------------------------------------- |
| Indent at each producer (chosen)                 | yes                       | One change per site; callers parse the value.                          |
| Leave declared and accept the compact gap        | no                        | The scan reports it even inside a declared module.                     |
| Route the Node helpers through a shared renderer | no                        | Each helper is a standalone plain-Node gate script with no shared lib. |

### CHANGELOG

One bullet under `[Unreleased]` records the `[screen]` declaration and the indented JSON prints;
no verdict changes.

## Risks / Trade-offs

- A consumer comparing the raw text of a helper's stdout would see new whitespace → every in-repo
  caller and test parses the JSON; no in-repo consumer compares raw text.
- The exact list means a future module that writes reports a gap → intended; the repair line in
  `ethos status` names the contract section.
- Until `screen-surface` lands, the installed hook runtime refuses `[screen]` → the profile is
  edited only after the lane refreshes onto the landed head.
