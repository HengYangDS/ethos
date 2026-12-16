# Proposal

## Why

The full proof's `local-install-smoke` gate refuses a checkout whose environment runs on a Python
that cannot be copied as a relocatable image, such as Homebrew's framework build. It refuses with
the one code `hook_runtime_interpreter_source_unavailable`, which names neither the interpreter it
read nor what is wrong with it, and it refuses only after the readiness tier, the slot wait and
most of the proof have run. On 2026-12-15 a lane lost its first proof round this way;
`defects/lane-venv-on-a-non-relocatable-python.md` records it as open.

## What Changes

- The refusal names its cause beside the existing code: a framework build, an identity that differs
  from the interpreter that runs the proof, or a layout that cannot be copied. Each of the three is
  a registered code with its repair; the existing code stays first, so a reader keyed on it is
  unchanged.
- A new readiness gate, `interpreter-source`, runs the same check on the interpreter the proof's
  package gates will run under, before the proof waits for its slot or host load. A checkout whose
  interpreter the install smoke would refuse is refused in seconds, with the same codes.
- The defect entry moves to `state: "closed"`.

Not breaking: a checkout whose interpreter the install smoke admits passes the new gate, and every
refusal keeps the code it carries today.

Out of scope: choosing an admitted interpreter when a lane's environment is built (the lane's own
bootstrap does that), and the commit guard's attribution of a path to an archived Change; each is a
Change of its own.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `quality`: the full proof refuses a non-copyable interpreter in its readiness tier, and the
  refusal names its cause.

## Impact

- `src/ethos/adapters/repo/runtime/materialization/python_environment.py`: the admission returns
  its reason; the refusal carries it.
- A provider for the new gate in `src/ethos/adapters/gates/`, and its row in
  `system/repository-gates.toml`.
- `src/ethos/contracts/codes/gaps.toml`: three codes with their repairs.
- Tests beside each; `defects/lane-venv-on-a-non-relocatable-python.md`; `CHANGELOG.md`.
