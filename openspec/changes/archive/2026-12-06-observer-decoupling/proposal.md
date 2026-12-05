# Proposal

## Why

ETHOS gives a native attempt that declares a Python runtime report its own observer: two
standard-library modules that record the session child's interpreter beside one Ruff launch or one
pytest session. Since the Change `python-314`, the observer is delivered as the invoking runtime's
whole wheel, which declares `Requires-Python: >=3.14,<3.15`, and the two modules rely on Python
3.14's deferred annotations. A managed repository whose session runs Python 3.13 or older cannot
install the observer, so its native gate fails. That restricts the Python line of every managed
repository that declares a Python runtime report, against the owner's constraint that ETHOS does not
restrict a managed repository's Python version (owner-words D-74), and the owner ruled on
2026-12-05 to decouple the observer before the tag of 0.2.0-beta.14 (owner-words C-20, D-76).

Read on dev `8e8e7f7e7`: from a directory holding only the two modules, Python 3.9 fails with a
`TypeError` and 3.11 to 3.13 with a `NameError` on import; with `from __future__ import annotations`
restored, 3.9 and 3.11 to 3.15 import both. The only managed consumer, `openai-responses-proxy`,
checks the supplied requirement's form (`ethos @ <file URI>#sha256=<digest>`, a `.whl`, a matching
digest) and installs it with `--no-deps`; it reads no version, name or metadata.

## What Changes

- A native attempt that declares a Python runtime report receives an observer wheel derived from
  the invoking runtime's verified wheel: the five package markers and the two observer modules,
  byte for byte, packed without compression in a fixed order with fixed times, tagged
  `py3-none-any`, with the runtime's normalized version and `Requires-Python: >=3.9`. It is cached
  by its digest beside the runtime store's packages, outside the directory that holds the engine
  wheel. The environment variable, the requirement's form and the module names stay as they are.
- The two observer modules restore `from __future__ import annotations`, and Ruff checks them at
  the target `py39` (`per-file-target-version`), so the existing `ruff` gate keeps the observer's
  interpreter floor.
- The Ruff observer registers its audit hook when a launch starts, once per process, instead of at
  import.

Not breaking: the consumer's checks accept the observer wheel unchanged (read in its source; the
copies run is the proof). The engine keeps `>=3.14,<3.15`.

Out of scope: delivery without installation (a file or directory the session child runs
directly), which would change the consumer's contract; a separate distribution; any change to how
a runtime record is judged.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `quality`: MODIFIED `A native attempt supplies its own observer`.

## Impact

`src/ethos/adapters/repo/runtime/materialization/input_resolution.py` (the requirement names the
observer wheel), a new module beside it that packs the observer wheel,
`src/ethos/domain/quality/nox.py`
and `src/ethos/surface/pytest/plugin.py` (the future import; the hook registration),
`.config/checks/ruff/ruff.toml`, `CHANGELOG.md`, and their tests. The runtime store gains a sibling
directory of content-addressed observer wheels. No command, operation, request field or gap code is
added.
