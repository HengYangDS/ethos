# Design

## Context

See [the proposal](proposal.md). A proof returns early from two places before its first gate: the
repository's own state is refused, or the plan is. A host proof whose policy is refused reports
`executed` as false and no gate. `data.not_run` already names such gates in a readiness run and in
a host proof whose admission is refused. Prewrite passes on only the first gap
of the scope report, and that report names a missing heading only for a path inside the Change.

## Goals / Non-Goals

**Goals:**

- A reader of a refusal can tell a gate that failed from a gate that never ran.
- The gap that has to be repaired first is in the list that the refused command prints.

**Non-Goals:**

- Running a selected gate while the repository holds another gap. The readiness run executes the
  static gates today.
- The other cases of `focused-proof-result`: a host run that binds no tree, and an interrupted tool.
- A repair for every code.

## Decisions

- **The existing field, at every return before the first gate.** `data.not_run` and
  `data.executed` are what readers of the readiness and host results know. Alternative: a
  diagnostic of its own kind, a second way to say one thing.
- **The human line reads the field.** Every result whose data names gates that did not run prints
  it, so the readiness run says it too. Alternative: a line for this one refusal.
- **The next action stays.** For unproven axes it is the full proof, which an accepted requirement
  fixes. Alternative: name the readiness run there, rejected because a selected test gate is not in
  it.
- **The heading is named by the state, not by the path.** In the state that admits only drifted
  artifacts, the drift is why every other path is closed. The review of 2026-12-15 limited the
  heading to paths inside the Change because it was then added in every state. Alternative: name it
  always, which that review refused with reason.
- **Prewrite passes on the heading gaps of the scope report, beside its first gap.** It reads the
  code, because a refused report reaches prewrite without the state that closed the path.
  Alternative: pass on every gap, which would repeat one code for each path of a large request.

## Risks / Trade-offs

- [A caller that reads the first gap alone] → the uncovered path stays first.
- [A repair names an option that is renamed later] → the repairs name commands that the command
  reference holds, and a rename changes both in one search.
