# Design

## Context

See proposal.md for the problem. Three facts shape the approach.

- The install smoke checks the interpreter that runs it: `tools/ci/delivery/acceptance/effect.py`
  takes `ProjectRuntime.discover(ROOT).python`, which is `sys.executable`, and a command gate runs
  under the checkout's `.venv/bin/python` (`adapters/repo/gate_policy.py`, `repository_python`).
  So the interpreter the gate will judge is known before any gate runs.
- `require_python_image_source` (`adapters/repo/runtime/materialization/python_environment.py`)
  tries the venv's base, then every installed candidate of the same version, and refuses with one
  code when none is admitted. `_admitted_python_image_source` rejects a candidate for any of several
  conditions and returns `None` for each, so the cause is discarded where it is known.
- The full proof runs its readiness tier (every gate that is neither `test` nor `package` and
  depends on none) before it waits for its slot (`application/proof/operation.py`,
  `run_plan_checks`), and stops there when a readiness gate fails. `ethos prove --readiness` runs
  that tier alone.

## Goals / Non-Goals

**Goals:** the requirements in `specs/quality/spec.md`, with one function deciding admission for
both the readiness gate and the install smoke.

**Non-Goals:** building lane environments on an admitted interpreter; reordering or splitting the
install smoke; a check outside the full proof (status, prewrite).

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

The rejections fold into three codes by what the reader must change:

| Code                                           | Conditions                                                                                                 | Repair                              |
| ---------------------------------------------- | ---------------------------------------------------------------------------------------------------------- | ----------------------------------- |
| `hook_runtime_interpreter_framework_build`     | `python_framework` is set                                                                                  | rebuild on a standalone interpreter |
| `hook_runtime_interpreter_identity_mismatch`   | version, ABI, implementation or architecture differ                                                        | rebuild on the pinned version       |
| `hook_runtime_interpreter_layout_not_copyable` | the source is missing, unreadable or relative, not its own prefix's interpreter, or links outside its tree | rebuild on a standalone interpreter |

Alternative: one code per condition (seven). Rejected: four of them call for the same repair, and a
reader who must tell them apart has the facts in the refusal's evidence anyway.

### A readiness gate, not a preflight inside `ethos prove`

The check is declared as a provider gate, `interpreter-source` (`kind = "package-readiness"`,
`execution_mode = "provider"`), required in the full proof set. Its provider observes the
checkout's interpreter and calls `require_python_image_source` on it.

Alternative: a branch in `_proof_preflight`. Rejected: the preflight is product code that knows no
repository's gates, so it would have to infer from the plan that an install smoke is present, and a
repository without one would carry a check it never needs. A declared gate is chosen by the
repository's own proof set, runs in `ethos prove --readiness` without new code, and its evidence is
recorded like any other gate's.

Alternative: move `local-install-smoke` itself into the readiness tier. Rejected: it depends on
`build` and runs for minutes; the point is a check of seconds before the wait.

The gate's kind keeps it out of the `test` and `package` kinds that `_tiers` sends after
admission, and it depends on nothing, so it lands in the readiness tier by the existing rule.

Being in the readiness tier is not enough to stop the install smoke: the runner skips a gate only
when its own `depends_on` failed, so a refused interpreter left `local-install-smoke` to run and
fail after the wait. `local-install-smoke` therefore depends on `interpreter-source` as well as
`build`: a refused interpreter settles the smoke by the rule the graph already has, without a new
skip mechanism. The dependency sits on the smoke rather than on `build`, because packaging does not
read whether the interpreter can be copied, and a plan that selects `build` alone must not be
refused for a check it never runs; in a refused full proof `build` therefore still runs. A
readiness tier that fails still runs the rest of the plan, and without host admission; that is the
proof's behaviour for every readiness gate, and it is recorded as a defect of its own rather than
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

- [The gate adds one interpreter probe per full proof] → One `observe_python_facts` subprocess, and
  `uv python list` only when the base is refused; seconds against the round it saves.
- [A host where the smoke's interpreter differs from `.venv/bin/python`] → None today: both resolve
  to the checkout's venv. If a later Change runs gates under another interpreter, the provider
  follows `repository_python`, which that Change would move.
- [A repository whose proof set omits the install smoke] → It omits this gate too: both are rows of
  the repository's own `repository-gates.toml`.

## Survey

`tool-survey` on 2026-12-16 listed no Skill, CLI or installed tool that judges a Python image's
relocatability; the judgement is ETHOS's own admission rule, so the change reuses that function.
