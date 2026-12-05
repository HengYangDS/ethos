# Design

## Context

Every reading below was taken in the `work/20261204-python-314` lane at base
`67e87340b41c9c1d1de0b9638b3efa3778ff6ce5` (the beta.13 tag's peeled commit) on 2026-12-05. The
lane has since merged dev `6164bfecb`; the rows keep the readings of that first base, line numbers
included.

| Fact | Reading |
| --- | --- |
| Declared line | `pyproject.toml:6` `requires-python = ">=3.12,<3.15"` |
| CI matrix | `.config/ci/pipeline.cue:248` `let pythons = ["3.12", "3.13", "3.14"]`; Linux x64 rows at `:272` (3.12) and `:273` (3.13) |
| Formatter target | `.config/checks/ruff/ruff.toml:3` `target-version = "py312"` |
| Future imports | 940 exact lines `from __future__ import annotations` across `src/`, `tests/`, `tools/` (`rg -c '^from __future__ import annotations$'`, 940 files, 940 lines) |
| Annotation reads | `rg __annotations__ src tools` → 0 |
| Modules without the import | 51 modules under `src/` that define a function or class: `contracts` 25, `application` 20, `surface` 3, `result.py`, `repository/context.py`, `adapters/repo/native_effect_attestation.py` |
| Chunk loops | `src/ethos/adapters/repo/git_attributes.py:165` (fields in threes); `src/ethos/adapters/repo/trust_anchor/verification.py:199` (chunks of 128) |
| Feature sites | `uuid4(` 9; `zstd` 1 (an inert Node tar option in `archive.mjs`); `os.walk` 7; `asyncio` 4 (one delivery tool); `zip(x[1:])` 1 |
| 3.14 constructors | the locked interpreter 3.14.10 provides `uuid6`, `uuid7`, `uuid8` |
| Spec obligations | `openspec/specs/quality/spec.md` "One aggregate check reports the per-push jobs" (scenario at 3.12/3.13) and "Suite legs repeat the test suite once for a release" (3.12 and 3.13) |
| Adopter defect | `src/ethos/repository/paradigm/report.py` `_owner_file_gaps`: `carrier != path` gates the move gap, so a path equal to its own canonical carrier falls into the `configuration-carrier` refusal |

## Goals / Non-Goals

Goals:

- One supported interpreter line, `>=3.14,<3.15`, declared and enforced where the repository
  already declares and runs it.
- Every 3.14 feature the product can use decided once, with the measured verdict recorded.
- The beta.13 adopter defect fixed with a regression.

Non-Goals:

- Any change to what the paradigm demands of managed repositories' Python versions.
- Re-creating the beta.13 release-day records; beta.14 gets its own.

## Decisions

1. **One interpreter line: `>=3.14,<3.15`.**
   - **Rests on:** the owner's words of 2026-12-05 (3.12 and 3.13 leave; do not constrain managed
     repositories). They replace the 2026-11-26 rule that ETHOS supports 3.12–3.14 because its
     observer runs in consumers' interpreters; a later owner word governs.
   - **Considered:** keeping 3.12–3.13 so consumers need not upgrade, which the owner weighed and
     declined.
   - **Chosen because:** the owner chose it; the consequence — ETHOS installs under 3.14 from this
     release on — is stated in the proposal rather than softened. The replaced rule's reason, the
     observer, does not leave with the rule: the open question holds it.
2. **One CI Python.** The conformance matrix becomes one leg per platform at `3.14`; the two
   Linux x64 suite rows for 3.12 and 3.13 leave, and with them the two-tier selection expression,
   since one supported version leaves no fuller tier. Both projections are regenerated from
   `pipeline.cue`, not edited. A conformance job takes its name from its matrix coordinates and
   the suite leg declares its job id beside its coordinates (quality spec, "Hosted check names are
   stable identities"), so the removed legs' names vanish; the tiers, aggregate and suite-leg
   requirements restate accordingly in the delta. Both conformance legs now sit on a release leg's
   runner and Python, so both catalog the kept runtime archive on every push, which the macOS leg
   did only in a full run before; in the push run of the lane's head the two legs took 13 and 17
   minutes of their 35-minute timeout.
3. **`py314` in ETHOS's carrier, and no further.** `_expected_settings` merges
   `formatter.settings`, the paradigm's `declared` defaults, then any same-typed non-empty
   declaration the repository makes (`report.py:_expected_settings`). So the paradigm's
   `target-version = "py312"` fills only an absent setting, and a repository that declares its own
   keeps it. The paradigm contract is not edited. The carrier has a second reader, though: it
   ships in the wheel as the common Ruff settings, and the format check renders every repository's
   Python under it. At `py312` that target coincided with the fleet's. At `py314` it would write
   `except A, B:` into a repository that has no Ruff carrier, and refuse a file wherever a carrier
   declares no target. Ruff therefore gets the repository's own target
   (`python_target.layout_option`) in the batch format check and in the single render: the
   carrier's, following `extend` inside the repository, else the paradigm's declared default. A
   declaration it cannot follow passes none, and a disagreement between the renders stays refused.
   The pre-commit hook, which checks staged Python under the shipped settings where a repository
   has no carrier, passes that default with them. On seven sample repositories the lane renders
   each file as dev does. The static check's fuller order (Ruff's root configuration, then
   `requires-python`) is where a later Change would join if layout should follow it; this one
   keeps dev's results. The fixture repositories seed their formatter carriers at the paradigm's
   declared defaults for the same reason: a fixture that copied ETHOS's carrier would declare
   `py314` above the `>=3.12` floor it declares for itself. The Python library starter is not
   touched and still scaffolds at `>=3.12`.
4. **The 940 future imports leave.** 3.14 evaluates annotations lazily by default (PEP 649/749);
   the import only opts into the same behavior through the old machinery. No module reads
   `__annotations__` directly (measured 0); the readers are indirect: Pydantic, `inspect.signature`
   in the gate router, Cyclopts and the MCP SDK on operation signatures, and `get_type_hints` in
   the catalog test. The full suite and the type check are the proof. 51 modules under `src/` that
   define a function or class never carried the import, 48 of them in the `application`,
   `contracts` and `surface` layers, because there an annotation is read at runtime: Pydantic
   builds the request and result models, Cyclopts and the MCP server build commands and tools from
   operation signatures, and one `TypeAdapter` validates `NativeEffect`. Under `py312` Ruff left
   such a module's imports alone; under `py314` it treats every annotation as deferred and offers,
   as an unsafe fix, to move them into type-checking blocks. The Ruff carrier therefore exempts
   those three layers and the `NativeEffect` module from the typing-only-import rules, and their
   imports stay where they were. The exemption names the layers, 106 modules, and not the 48 files
   that need it today: a layer is where an annotation is a runtime contract, so a new operation or
   model starts under the right rule, and a file list would have to be kept beside the code. Its
   cost is that Ruff no longer asks the other modules of those layers to move a typing-only
   import. `result.py` and `repository/context.py` have no runtime reader and follow the rule.
   `proof/operation.py` imports `Path` at runtime like the other implementations, so the catalog
   test reads every signature without a special case, and
   `tests/architecture/test_runtime_annotations.py` requires every model and module-level adapter
   to build its schema. Outside those layers a gate provider may annotate with a name imported
   only for type checking, so the gate router reads a provider's signature as forward references
   (`annotationlib.Format.FORWARDREF`).
5. **`itertools.batched` at the two measured sites.** `git_attributes.py` walks `fields` in
   threes and `trust_anchor/verification.py` slices 128 revisions at a time; both express
   "consecutive chunks" that `batched` states directly. `git_attributes.py` refuses a field count
   that is not a multiple of three before its loop, so no partial chunk reaches it, and the
   trust-anchor loop hands each chunk of at most 128 revisions to one `git` call as the slices
   did. Both modules' tests pass unchanged.
6. **Each remaining 3.14 feature gets a recorded verdict.**
   - PEP 750 template strings: **declined**. A Template serves a processor that escapes per target
     syntax; product code composes no runtime Markdown or HTML (the Markdown modules read carriers;
     human-facing output is JSON through the serializer, or authored Markdown). Reconsider when a
     renderer composes runtime values.
   - PEP 784 `compression.zstd`: **declined**. The only occurrence is an inert Node tar option in
     an `.mjs` archive adapter; product Python has no compression seam.
   - Free-threaded build: **declined**. The locked interpreter is the standard build, and heavy
     work is subprocess- and host-queue bound.
   - Subinterpreters (PEP 734): **declined**. No one-process isolation need is shown.
   - `uuid.uuid7`: **declined here.** The 3.14.10 interpreter has it, and 9 `uuid4` sites exist,
     but those identifiers are evidence-facing formats with their own owner; moving the format
     belongs to a Change that owns it.
   - `annotationlib`: **used once**, for the gate router's forward-reference read (decision 4).
     asyncio 3.14 improvements: **not applicable** (asyncio appears only in one delivery tool).
7. **A path that is its own canonical carrier is admitted.** In `_owner_file_gaps`, when
   `carrier == path` the file already sits where the paradigm would move it, so nothing is
   yielded. A carrier elsewhere still yields `configuration-owner`; a foreign file in a tool
   directory still yields `configuration-carrier`. The regression names all three.
8. **The documents follow the one line.** `verification.md`'s delivery-test row and
   `release-and-publication.md`'s note move to 3.14; the `pipeline.cue` duration comment is
   rewritten for the one leg it now describes.

## Risks / Trade-offs

- The sweep is mechanical but wide; a missed dependency on eagerly evaluated annotations would
  surface at annotation use, not import. The schema census, the catalog test and the full suite
  bound it.
- Hosted capacity shrinks with the two legs; the matrix keeps both operating systems and both
  architectures (quality gates on Linux arm64, local proof on macOS arm64, one Linux x64 leg).
- `uv lock` re-resolved under the new line: its `requires-python` became `==3.14.*`, the markers
  of the removed interpreters left, `pyyaml-ft` left with them, and no package version moved.
- Consumers on 3.12 or 3.13 cannot install this release; the owner accepted that consequence of
  the one line.
- The observer that a native attempt supplies is the product wheel, so from this Change on a
  session on another interpreter cannot install it (open question).

## Migration Plan

One landing. The release head moves to beta.14, pulled forward from 2026-12-12; the release-day
records are created fresh at the landing. No data or evidence format changes; the carrier fix
only admits what the rule always meant.

## Open Questions

- Whether the observer keeps working in a managed repository's session on an interpreter other
  than 3.14. "A native attempt supplies its own observer" (quality) makes the observer the product
  wheel, which this Change limits to 3.14, and `openai-responses-proxy` declares Python runtime
  reports on sessions at 3.12 and 3.13. The question is with the owner. This Change does not
  decide it, and beta.14 is not tagged before it is settled.
