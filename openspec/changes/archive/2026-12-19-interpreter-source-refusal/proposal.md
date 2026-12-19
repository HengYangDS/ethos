# Proposal

## Why

The full proof's `local-install-smoke` gate refuses a checkout whose environment runs on a Python
that cannot be copied as a relocatable image, such as Homebrew's framework build. It refuses with
the one code `hook_runtime_interpreter_source_unavailable`, which names neither the interpreter it
read nor what is wrong with it. On 2026-12-15 a lane lost its first proof round this way;
`defects/lane-venv-on-a-non-relocatable-python.md` records it as open.

## What Changes

- The refusal names its cause beside the existing code: a framework build, an identity that differs
  from the interpreter that runs the proof, or a layout that cannot be copied. Each of the three is
  a registered code with its repair; the existing code stays first, so a reader keyed on it is
  unchanged.
- The provider that will run the same check in a proof's readiness tier is written and registered
  in the gate-provider catalog; no repository gate declares it yet.

Not breaking: every refusal keeps the code it carries today, and a checkout whose interpreter the
install smoke admits passes as before.

Out of scope: the readiness gate itself. Declaring `interpreter-source` in
`system/repository-gates.toml`, adding it to the `full` proof set, making `local-install-smoke`
depend on it, closing the defect entry and the spec requirement that goes with it belong to a
follow-up Change: a checkout whose installed ETHOS runtime predates the gate cannot plan a
repository policy that declares it. Out of scope too: choosing an admitted interpreter when a
lane's environment is built (the lane's own bootstrap does that), and the commit guard's
attribution of a path to an archived Change; each is a Change of its own.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `quality`: an interpreter-source refusal names its cause.

## Impact

- `src/ethos/adapters/repo/runtime/materialization/python_environment.py`: the admission returns
  its reason; the refusal carries it.
- `src/ethos/contracts/codes/gaps.toml`: three codes with their repairs.
- `src/ethos/adapters/gates/interpreter_source.py`: the provider, with its entries in
  `src/ethos/contracts/gate-providers.toml` and `src/ethos/contracts/gate-inputs.toml`.
- Tests beside each; `CHANGELOG.md`.
