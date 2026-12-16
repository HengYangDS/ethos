# Tasks

## 1. The refusal names its cause

- [x] 1.1 Register `hook_runtime_interpreter_framework_build`,
      `hook_runtime_interpreter_identity_mismatch` and
      `hook_runtime_interpreter_layout_not_copyable` in `src/ethos/contracts/codes/gaps.toml`, each
      with its repair. Done when the gap-registry architecture tests pass.
- [x] 1.2 Make `_admitted_python_image_source` return its reason and `require_python_image_source`
      refuse with the base's reason after `hook_runtime_interpreter_source_unavailable`. Done when a
      unit test refuses a framework base with both codes in that order, a mismatched candidate with
      the identity code, and a linked-out tree with the layout code, and the module's existing tests
      pass.
      The three cases are `test_a_refused_image_source_names_the_reason_read_for_the_venvs_base`;
      the module's 43 tests pass.

## 2. The readiness gate

- [x] 2.1 Add the provider `interpreter_source_report` in `src/ethos/adapters/gates/`: it checks the
      interpreter that `repository_python` resolves for the root, or `sys.executable` without one,
      and reports the refusal's gaps. Done when unit tests show a pass for an admitted interpreter
      and a block naming both codes for a refused one.
      `tests/unit/adapters/gates/test_interpreter_source.py`, three cases.
- [x] 2.2 Declare `interpreter-source` in `system/repository-gates.toml` and add it to the `full`
      proof set. Done when the gate-registry tests pass and `readiness_tier` of the full plan
      includes it.
      Its dimension is `interpreter-admission`, so `local-install-smoke` stays the one
      `installability` owner; 2,111 registry-related tests pass on two workers.
- [x] 2.3 Move `defects/lane-venv-on-a-non-relocatable-python.md` to `state: "closed"` and add the
      changelog line. Done when the documentation gates pass on the head.

## 3. Integration

- [x] 3.1 Run `ethos prove --readiness --execute` in this lane and confirm `interpreter-source`
      passes on the mise interpreter. Done when the result names the gate as passed.
      On `5a7909252` the readiness run passed and the gate's record shows `pass` in 3.0 s; a venv
      made from Homebrew's framework Python was refused with the class and framework codes.
- [x] 3.2 Answer the independent review's five findings in code and in this Change's design.
      Done when each finding is answered in the triage record and the focused tests pass.
      `build/runtime/work/hardening/lane/proof/review-ee106876b-5a7909252.triage.md`; the gaps,
      the provider's `open` registration and the probe's failure path are the code.
- [x] 3.3 Answer the independent reader's three findings. Done when a refused interpreter settles
      both package gates and the tier test would fail on a `package` kind or a missing dependency.
      `build` depended on `interpreter-source` at that head; 3.4 moved the dependency to the smoke.
- [x] 3.4 Answer the second model review's two findings. Done when `local-install-smoke` depends on
      `interpreter-source` and `build` does not, each interpreter gap names the interpreter it is
      about, and the toolchain and provider tests pass.
      `b984a839d`: `build` depends on `ruff` and `dependency-vulnerabilities`, the smoke on `build`
      and `interpreter-source`; both gap meanings name their interpreter.

## Workflow follow-up

- The commit guard's attribution of a path to an archived Change before the active one that
  declares it is a defect of its own, outside this Change.
- A proof whose readiness tier fails still runs the remaining gates, and without host admission:
  the runner skips a gate only when its own dependency failed, and `application/proof/operation.py`
  skips the admission scope when readiness is not all-passed.
