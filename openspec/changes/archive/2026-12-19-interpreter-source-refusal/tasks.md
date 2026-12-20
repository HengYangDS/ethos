# Tasks

## 1. The refusal names its cause

- [x] 1.1 Register `hook_runtime_interpreter_framework_build`,
      `hook_runtime_interpreter_identity_mismatch` and
      `hook_runtime_interpreter_layout_not_copyable` in `src/ethos/contracts/codes/gaps.toml`, each
      with its repair. Done when the gap-registry architecture tests pass.
      `tests/architecture/test_gap_registry.py`: 19 passed; the architecture suite (45 files)
      passes on `b156946d8`.
- [x] 1.2 Make `_admitted_python_image_source` return its reason and `require_python_image_source`
      refuse with the base's reason after `hook_runtime_interpreter_source_unavailable`. Done when a
      unit test refuses a framework base with both codes in that order, a mismatched candidate with
      the identity code, and a linked-out tree with the layout code, and the module's existing tests
      pass.
      `test_a_refused_image_source_names_the_reason_read_for_the_venvs_base` (three cases),
      `test_an_invalid_invocation_names_the_layout_cause` (two); the four focused files pass (119
      passed) and the two adapter files pass again after the review repairs (49 passed).

## 2. The provider and its catalog entries

- [x] 2.1 Add the provider `interpreter_source_report` in `src/ethos/adapters/gates/`: it checks the
      interpreter that `repository_python` resolves for the root, or `sys.executable` without one,
      and reports the refusal's gaps. Done when unit tests show a pass for an admitted interpreter
      and a block naming both codes for a refused one.
      `tests/unit/adapters/gates/test_interpreter_source.py`, four cases.
- [x] 2.2 Register `provider.interpreter-source` in `src/ethos/contracts/gate-providers.toml` and
      name it under `open` in `src/ethos/contracts/gate-inputs.toml`. Done when the provider-catalog
      and input-key tests pass.
      `tests/unit/adapters/gates/test_input_key.py` and `test_interpreter_source.py` pass.
- [x] 2.3 Add the changelog line. Done when the documentation gates pass on the head.
      The line is in `CHANGELOG.md` under `### Fixed`; the formatting, Vale and documentation
      gates run in precheck and the full proof on this head.

## 3. Integration

- [x] 3.1 Answer the independent review of this Change's code in code and in its design. Done when
      each finding is answered in the triage record and the focused tests pass.
      `build/runtime/work/hardening/lane/proof/review-41006de94-d2dcac169.triage.md` answers all
      seven findings of `41006de94..d2dcac169`; the code answers are in `b156946d8`, the two kept
      answers are in the Change design.
- [x] 3.2 Confirm the trimmed Change admits its plan under the installed runtime: the predecessor
      plan comparison reports equal plans and the proof plan stays as on base.
      `predecessor-compare.zsh interpreter-source-refusal` at `b156946d8`: installed runtime
      `3715a089f48b` and lane plans both read, all three compared keys equal, `compare exit=0`.

## Withdrawn

- 2.4 Withdrawn by D-166 (option 1, 2026-12-17 13:18:02): declare `interpreter-source`
  in `system/repository-gates.toml`, add it to the `full` proof set and make
  `local-install-smoke` depend on it. The installed runtime of a checkout cannot resolve a gate it
  does not know. This returns in the follow-up Change that lands the gate.
- 2.5 Withdrawn by D-166 (option 1, 2026-12-17 13:18:02): move
  `defects/lane-venv-on-a-non-relocatable-python.md` to `state: "closed"`. The defect is closed
  when the readiness gate refuses the interpreter before the slot wait. This returns with 2.4.
- 3.3 Withdrawn by D-166 (option 1, 2026-12-17 13:18:02): run
  `ethos prove --readiness --execute` in this lane and confirm `interpreter-source` passes. This
  returns with 2.4.

## Workflow follow-up

- The commit guard's attribution of a path to an archived Change before the active one that
  declares it is a defect of its own, outside this Change.
- A proof whose readiness tier fails still runs the remaining gates, and without host admission:
  the runner skips a gate only when its own dependency failed, and `application/proof/operation.py`
  skips the admission scope when readiness is not all-passed.
