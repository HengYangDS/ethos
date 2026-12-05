## 1. Observer modules

- [x] 1.1 Restore `from __future__ import annotations` in `src/ethos/domain/quality/nox.py` and
  `src/ethos/surface/pytest/plugin.py`, and declare `per-file-target-version` `py39` for exactly
  those two files in `.config/checks/ruff/ruff.toml`. Done when `ruff check` passes on them and
  refuses each of them with the future import removed. Done: `f94a73cba`; Ruff refuses each
  module with the import removed and on 3.14-only syntax.
- [x] 1.2 Register the Ruff observer's audit hook on the first `run_ruff`, once per process,
  instead of at import. Done when importing the module adds no audit hook and two launches in one
  process each record one. Done: `f94a73cba`; `test_importing_the_ruff_observer_adds_no_audit_hook`
  counts 0 at import, then one hook and one launch per launch through `main`; a review found the
  cache guard was not single-execution, so the check and the set now happen under one lock and the
  record is an event.

## 2. Observer wheel

- [x] 2.1 Add the function that derives the observer wheel from the verified engine wheel (the
  seven entries, stored, sorted, fixed times, modes and creator; `METADATA`, `WHEEL`, `RECORD`),
  cached by digest under `observers/<sha256>/` beside `packages/`. Done when two builds give the
  same digest and the wheel's entries equal the engine wheel's bytes. Done: `f4e92907b`; two
  builds give one digest, the entries equal the engine wheel's bytes, and every member records
  creator 3. A review widened the source's refusal to every unreadable class (decode, encryption,
  unsupported or corrupt compression) and asked for the fixed creator; a later one pinned each of
  those classes by a test and pins the creator under a host whose default is 0; the last one found
  that the metadata header was read past the encryption guard, so every member read now goes
  through the one guarded reader and the header's case is tested.
- [x] 2.2 Make `invoking_runtime_requirement` name the observer wheel. Done when the attempt's
  requirement names a `py3-none-any` wheel with `Requires-Python: >=3.9`, a changed engine wheel
  still refuses before launch, and `selected_runtime_wheel` still finds exactly one wheel under
  `packages/<sha>/`. Done: `f4e92907b`; `test_invoking_runtime_names_the_observer_wheel_it_derives`
  covers name, refusal and one wheel, and a verified wheel whose entries cannot be read refuses
  with the derivation's own code `observer_wheel_source_invalid`, not as missing provenance; the
  requirement's exact form, `%2B` included, stays asserted. A later review added the refusal of an
  unwritable observer store under `observer_wheel_unavailable`, and the expectation is now computed
  from the pure derivation instead of a second write into the product's store.
- [x] 2.3 Install the observer wheel into an environment of an interpreter older than 3.14 found on
  the host (3.12 or 3.9) and run `python -B -I -m ethos.domain.quality.nox run` with one Ruff argv.
  Done when the run records that interpreter; the test is skipped with its reason where no such
  interpreter exists. Done: `f4e92907b`; the 3.12 install-and-run test passed on this host, not
  skipped.

## 3. Records

- [x] 3.1 State the change under `[Unreleased]` in `CHANGELOG.md`. Done when the entry names the
  observer's interpreter line and that consumers change nothing. Done: `838cecec6`, under Fixed and
  in the corrected 3.14 bullet.
- [x] 3.2 Read the quality specification delta against the code and run
  `openspec validate observer-decoupling --strict`. Done when validation passes. Done:
  `openspec validate observer-decoupling --strict` passes.

## 4. Consumer acceptance

- [x] 4.1 Run `openai-responses-proxy`'s `python-quality` gate in a disposable copy of that
  repository with a candidate runtime built from this lane's head. Done when the gate passes and
  its attempt receipt names the observer wheel's digest. That repository declares Python 3.14
  since 2026-12-05, so this proves the consumer's tree and gate pass; an interpreter older than the
  engine's is proved by task 2.3's 3.12 install-and-run test. Done: the copy at
  `build/runtime/work/consumer-proxy/openai-responses-proxy` proved under a runtime installed from
  head `4af56d81b` (installation `e2247294`, `source_commit` equal to that head) on 2026-12-06;
  all 10 gates passed, `python-quality` included, and its attempt's evidence zip `4bb8eef2` carries
  `observer_requirement` naming the derived wheel with `sha256=d4c23e62`, whose file hash under
  the runtime's `ethos/observers/d4c23e62/` equals that digest.
