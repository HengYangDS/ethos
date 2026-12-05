# Design

## Context

The quality specification's requirement `A native attempt supplies its own observer` makes the
attempt hand its command one hashed direct reference in `ETHOS_NATIVE_OBSERVER_REQUIREMENT`. The
session child installs it and runs `python -m ethos.domain.quality.nox run` for Ruff or loads
`-p ethos.surface.pytest.plugin` for pytest. Today the reference names the invoking runtime's whole
wheel (`selected_runtime_wheel`, `packages/<wheel sha256>/ethos-*.whl`), so the observer carries
the engine's interpreter line. The two modules are 118 and 57 lines and import only the standard
library; `pytest` and `collections.abc.Sequence` appear only under `TYPE_CHECKING`.

Three delivery forms were compared (draft
`beta-14/drafts/c20-observer-decoupling/design-draft-v3.md`,
two independent reviews of 2026-12-06):

1. an observer wheel under the unchanged contract;
2. a file or directory delivered without installation, which needs three consumer changes
   (the Ruff observer runs with `-I`, which ignores `PYTHONPATH`; pytest loads plugins by module
   name) and is a new refusal for the consumer's current tree under DR-0029's copies run;
3. a separate distribution with its own import name, which doubles the release surface.

## Goals / Non-Goals

Goals: the observer installs and runs on every interpreter from 3.9; the consumer's tree passes
unchanged; the observer's bytes stay bound to the verified engine wheel.

Non-goals: delivery without installation; a second distribution; changing how a runtime record is
judged (`adapters/gates/native/python.py`).

## Decisions

1. **Derive the observer wheel from the verified engine wheel at attempt time.** The function reads
   the seven entries (`ethos/__init__.py`, `ethos/domain/__init__.py`,
   `ethos/domain/quality/__init__.py`, `ethos/domain/quality/nox.py`, `ethos/surface/__init__.py`,
   `ethos/surface/pytest/__init__.py`, `ethos/surface/pytest/plugin.py`) from the wheel that
   `selected_runtime_wheel` returns after its digest check, so the chain of custody is
   engine wheel digest → entries → observer wheel digest. The derivation hashes the bytes it
   actually read against the digest that was verified, so a wheel replaced between that check and
   the read derives nothing. Building at engine build time instead
   would add packing code to the build hook and a wheel inside the wheel; reading installed files
   instead would lose the digest check.
2. **Pack deterministically without compression.** Entries in sorted order, each with the time
   1980-01-01 00:00:00, creator 3 (Unix) and mode 0644, stored, then `METADATA` (Metadata-Version
   2.1, Name `ethos`, the runtime's normalized distribution version, `Requires-Python: >=3.9`),
   `WHEEL` (`Root-Is-Purelib: true`, tag `py3-none-any`) and `RECORD` with urlsafe base64 SHA-256
   digests. A review measured byte-identical output for two builds on 3.12 and one on 3.14; a
   later one found that the creator field follows the host unless it is set, so it is set.
   Storing avoids the dependency of deflate's output on the zlib implementation, at about 4.6 KB
   more. A source this derivation cannot read — absent entries or metadata, an undecodable
   header, encryption (a member's or the metadata header's alike, since both go through the one
   guarded reader), an unsupported or corrupt compression stream — refuses with the derivation's
   own code, never as an escaping exception; each of those classes has a test. The
   store it writes to is not the source, so a store it cannot write refuses separately, as
   `observer_wheel_unavailable`.
3. **Keep the version as the engine's.** The wheel's file name differs from the engine wheel's by
   its tag. A `+observer` local label was rejected: the development line's versions already carry a
   local segment, and a label does not stop `--no-deps` from replacing an installed engine.
4. **Cache by digest outside the engine's package directory.** `observers/<observer sha256>/` beside
   `packages/`, written once through a temporary file and an atomic rename, read back and checked
   against its digest before use. `selected_runtime_wheel` globs
   `packages/<sha>/ethos-*.whl` and must keep finding exactly one wheel there. The store's
   retention scan skips `observers/` because the tree is derived, not evidence: decoding a wheel
   as a record carrier would refuse every preview, which a test pins for one stored wheel. No
   reclaimer retires it yet, unlike `packages/` and the runtime generations: one small wheel per
   engine wheel ever selected stays in `<git-common-dir>/ethos/observers/` after its engine wheel
   is reclaimed. The runtime retirement owner is the place to add that sweep (remove an
   `observers/<digest>/` that no retained generation's engine wheel derives); this Change records
   the gap instead of widening into it.
5. **Declare the observer's interpreter floor where the checker reads it.** The two modules restore
   `from __future__ import annotations`; `.config/checks/ruff/ruff.toml` adds
   `per-file-target-version` `py39` for exactly those two files. A review measured that Ruff then
   refuses both a removed future import and Python 3.14-only syntax in them.
6. **Register the audit hook at the first launch, and record the launch whatever the checker
   wrote.** `sys.addaudithook` cannot be undone; at
   import it hooks every subprocess of the importing process. The hook is added once, on the
   first `run_ruff`. The check and the record are one step under a lock, since a cache lookup is
   not a single-execution guarantee for two concurrent first launches. The record decodes the
   checker's captured output with replacement, because the record's purpose is to say what ran:
   a checker that writes a non-UTF-8 byte must not cost the whole record.
7. **Pack with the standard library.** Checked first (2026-12-06 02:0x, `tool-survey` and the
   runtime's dependencies): hatchling is the engine's build backend and is reproducible through
   `SOURCE_DATE_EPOCH`, but it is not a runtime dependency and needs a project tree and a
   subprocess; `uv build` needs the same and its output follows uv's version; pypa `wheel` is not a
   dependency; no installed Skill, CLI or tool derives a wheel from another wheel's entries. The
   derivation is about eighty lines of `zipfile`, `hashlib` and `base64` in one module, reusing
   `adapters/store/content_addressed.write_content_addressed` for the cache.

## Risks / Trade-offs

- A session that already holds the full engine distribution would have it replaced by the observer
  wheel on install (`--no-deps` installs the named distribution). No managed repository does this
  today; recorded, not handled here.
- The observer wheel is named `ethos` and holds two modules. Its identity in the attempt receipt is
  its digest, as before.
- The older-interpreter behavior is proved on this host by the real Python 3.12 install-and-run
  test, not by a managed consumer: `openai-responses-proxy`, the only repository that declares a
  `python-runtime-json` output, moved to Python 3.14 on 2026-12-05, so no managed session runs an
  interpreter older than the engine's.

## Migration Plan

None for consumers. The runtime store gains `observers/` on the first attempt that needs it.

## Open Questions

None.
