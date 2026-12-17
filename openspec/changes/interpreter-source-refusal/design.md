# Design

## Context

See proposal.md for the problem. Two facts shape the approach.

- The install smoke checks the interpreter that runs it: `tools/ci/delivery/acceptance/effect.py`
  takes `ProjectRuntime.discover(ROOT).python`, which is `sys.executable`, and a command gate runs
  under the checkout's `.venv/bin/python` (`adapters/repo/gate_policy.py`, `repository_python`).
  So the interpreter the gate will judge is known before any gate runs.
- `require_python_image_source` (`adapters/repo/runtime/materialization/python_environment.py`)
  tries the venv's base, then every installed candidate of the same version, and refuses with one
  code when none is admitted. `_admitted_python_image_source` rejects a candidate for any of several
  conditions and returns `None` for each, so the cause is discarded where it is known.

## Goals / Non-Goals

**Goals:** the requirement in `specs/quality/spec.md`, with one function deciding admission.

**Non-Goals:** the readiness gate that would run this check before the proof waits for its slot
(see "Where the readiness gate joins"); building lane environments on an admitted interpreter;
reordering or splitting the install smoke; a check outside the full proof (status, prewrite).

## Decisions

### The admission returns its reason; the refusal carries the first one

`_admitted_python_image_source` returns either the source facts or a reason code. The venv's base
is tried first, so its reason is the one a person can act on: `require_python_image_source` keeps
the base's reason, refuses with `("hook_runtime_interpreter_source_unavailable", reason)` when no
candidate is admitted, and keeps the existing code first so every current reader is unchanged.
`refusal(*gaps)` already carries several gaps, so no new channel is needed.

The leading code states its own repair too, because three consumers read only the first gap
(`application/lane/repair.py`, `land/release_acceptance.py`, `publication/operation.py`): without
one, an operator reaching the refusal through a lane repair saw a generic step instead of "rebuild
on a standalone interpreter". The repair is the standalone-interpreter one, which covers every
condition the three causes fold, and the cause's own row still names the narrower step for a
reader that reads both.

The rejections fold into three codes by what the reader must change. An `OutcomeError`'s message is
its leading gap, so a reader that prints only `str(error)` — the install smoke's traceback today —
shows `hook_runtime_interpreter_source_unavailable` and relies on its repair row; the named cause is
read from the outcome's gaps, as the provider does, and the follow-up gate reports it in the proof.
The two early refusals of `require_python_image_source` (a relative coordinate, or a coordinate that
is not the invoked interpreter inside its own prefix) also carry the layout code as their cause: the
layout row's meaning covers both conditions.

| Code                                           | Conditions                                                                                                               | Repair                              |
| ---------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ | ----------------------------------- |
| `hook_runtime_interpreter_framework_build`     | `python_framework` is set                                                                                                | rebuild on a standalone interpreter |
| `hook_runtime_interpreter_identity_mismatch`   | version, ABI, implementation or architecture differ                                                                      | rebuild on the pinned version       |
| `hook_runtime_interpreter_layout_not_copyable` | the source is missing, could not be examined or is relative, not its own prefix's interpreter, or links outside its tree | rebuild on a standalone interpreter |

Alternative: one code per condition (seven). Rejected: four of them call for the same repair, and a
reader who must tell them apart has the facts in the refusal's evidence anyway.

### The provider is registered, not yet declared

The check that a proof's readiness tier will run is the provider `interpreter_source_report`
(`src/ethos/adapters/gates/interpreter_source.py`), registered as `provider.interpreter-source` in
`src/ethos/contracts/gate-providers.toml`. No `system/repository-gates.toml` row declares it yet:
`predecessor_policy_gaps` (`adapters/mutation/proof_admission.py`) compares the plan of the
checkout's installed runtime with the lane's plan, and an installed runtime that predates the gate
cannot resolve its provider. The gate and its spec requirement therefore land in a follow-up Change
once the installed runtime knows it.

Alternative: declare the gate now anyway. Rejected: a lane that declares the gate while the
checkout's installed runtime predates it fails `proof_attestation_repository_policy_mismatch`.

### Where the readiness gate joins

The follow-up Change adds a `[[gates]]` row `interpreter-source` with
`kind = "package-readiness"`, `execution_mode = "provider"` and
`providers = ["provider.interpreter-source"]`, added to the `full` proof set. The existing tier rule
sends a gate that is neither `test` nor `package` and depends on nothing to the readiness tier,
which runs before the proof's slot wait and under `ethos prove --readiness`. `local-install-smoke`
then depends on it as well as `build`, so a refused interpreter settles the smoke through the
dependency rule the runner already has; the dependency sits on the smoke rather than on `build`,
because packaging never reads whether the interpreter can be copied. The gate keeps the
`interpreter-admission` dimension so that `local-install-smoke` stays the one `installability`
owner. A failed readiness tier still runs the rest of the plan, and without host admission; that is
the proof's behaviour for every readiness gate and is recorded as a workflow follow-up rather than
changed here.

### Interpreter observed, not inherited

The provider runs in the ETHOS process, whose `sys.executable` may be an installed runtime rather
than the checkout's `.venv`. It checks `<root>/.venv/bin/python` when it exists, which is the
interpreter the command gates resolve, and otherwise `sys.executable`. The rule is the one
`repository_python` states, made public by this Change so that the provider calls it rather than
restating it.

What the provider reads is not in the committed tree, so it is named under `open` in
`src/ethos/contracts/gate-inputs.toml`: its result is recorded and never reused for another tree
state, because the same tree on another host has another interpreter. A probe that cannot run the
interpreter at all (it was removed, or lost its executable bit) is refused with the leading code
and the operating system error's name, not reported as a gate-runner error: the operator's next
step is the same rebuild.

## Risks / Trade-offs

- [The provider is registered but no gate runs it yet] → No user-visible effect: a provider is
  resolved only by a gate that names it, and the provider's tests call it directly. The follow-up
  Change declares the gate.
- [A host where the smoke's interpreter differs from `.venv/bin/python`] → None today: both
  resolve to the checkout's venv. If a later Change runs gates under another interpreter, the
  provider follows `repository_python`, which that Change would move.

## Survey

`tool-survey` on 2026-12-16 listed no Skill, CLI or installed tool that judges a Python image's
relocatability; the judgement is ETHOS's own admission rule, so the change reuses that function.
