# Key the stated gates by which committed paths exist

## Why

A gate's input key covers the committed paths its provider's statement selects, and
`src/ethos/contracts/gate-inputs.toml` says that a statement names every path the provider's own
tools read. Some stated providers also judge which committed paths exist and of what kind. The
docs-registry provider does it for a relation's target, a link from a directory's README, a link
from a shipped page that an installed reader follows, and the other files of a README's directory.
The module-layout provider does it when it decides that a package directory is empty. The
skill-portfolio provider does it for each registry record's path. They read by existence, not by
content, and their statements select none of those paths. The open-file observation that proves
each statement does not see these reads, because a stat or a directory listing opens no file.

On 2026-12-19 the docs-registry and schemas providers, run on `a47119c69`, called stat on 39 and
34 committed files outside their statements. With `system/schemas/kernel/result.schema.json`
removed, the docs report gained `installed_navigation_unresolved:docs/reference/command-plane.md ->
…`, while the docs-registry key under a build not made from the proved tree stayed the same. An
independent review found the same for module-layout: removing a package's only non-Python file
blocks the gate with `module_layout_empty_package`, and the key does not change. Two such trees get
one key and two verdicts, and the record reports a `gate_input_mismatch` that no input explains.

The key changes and no verdict does, so this is a defect fix that the 0.2.0 freeze admits
(DR-0029, DR-0035).

## What Changes

- The key of every stated gate also covers the mode and name of every committed path, and a
  symbolic link's target. The contents of the paths that its statement does not select stay out.
- The table's header states why: no observation sees a stat, so the listing is part of every
  statement.
- A command gate and an unstated provider are keyed by the whole tree already. Their keys do not
  change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The requirement "Gate results carry an input key before any result is reused" keys a gate by
the committed paths its statement selects; the listing is part of what every statement selects, and
no verdict, gap or record schema changes.

## Impact

- `src/ethos/adapters/gates/input_key.py`: the key of a stated gate.
- `src/ethos/contracts/gate-inputs.toml`: the header line that states the listing.
- `docs/architecture/gate-runner.md`: the input-key section names the listing.
- The recorded results of the stated gates keep their old keys. The next run keys them anew, so
  their first comparisons read `none`.
