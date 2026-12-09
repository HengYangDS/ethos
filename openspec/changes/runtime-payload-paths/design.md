# Design

## Context

A runtime image is sealed with a manifest that maps each file to its digest, and three places
inventory the image again: the selection of a runtime (`require_selected_runtime`, which
`ethos hook install --runtime` reaches through `require_installed_runtime`), the verification of a
materialized runtime (`require_runtime_identity`), and the staging of a new one. The inventory
stops at the first bytecode path and every comparison raises the bare message
`hook_runtime_payload_mismatch`, so no caller can know which paths differ. `ethos hook install`
turns any `ValueError` into `hook_install_failed:<message>` and keeps an observation only for an
activation or process error. See proposal.md - Why.

## Goals / Non-Goals

**Goals:**

- One owner decides whether a payload matches its manifest and names what differs.
- The gap text stays `hook_runtime_payload_mismatch`, so every reader of the message is unchanged.

**Non-Goals:**

- Images without bytecode, or with deterministic bytecode: a design of the runtime build.
- Carrying the observation through paths that keep only the message: `ethos status`, the
  binding observation, and a selection that follows the accepted pin, which records the message
  as its state. Each can read the observation later from the same error.

## Decisions

**One payload check in the manifest module.** `require_runtime_payload(runtime, declared)`
inventories the runtime and, when the inventory differs from the declared files, raises an
`OutcomeError` whose outcome is the gap `hook_runtime_payload_mismatch` and whose observation is
`{runtime, unexpected, missing, changed, counts}`. Selection and materialization call it instead
of comparing two inventories themselves. `OutcomeError` is already the contract for a refusal that
carries data across an exception, and it is a `ValueError` whose message is its leading gap, so
every `except ValueError` and every comparison of the message keeps working.
Alternative: a new exception type with its own fields; rejected, since `OutcomeError` already
carries an outcome and an observation and readers know it.

**The inventory collects bytecode, then raises.** It records each `__pycache__` directory as one
path without descending into it, and each stray `.pyc` file, then finishes the walk and raises the
same `OutcomeError` with those paths as unexpected and the next action that deletes them below the
runtime. The raise comes after the walk's `try`, whose handler turns any `ValueError` into a plain
one and would drop the paths. An unreadable or unsafe entry stays a plain mismatch with no paths,
since its cause is not a list of files.

**Each list is sorted and cut at 20 paths; the counts are full.** An image with thousands of
bytecode files would otherwise make one refusal thousands of lines long; the first 20 paths and
the counts are enough to repair it.

**`hook install` reuses `contract_observation`.** The install already copies an activation
error's observation to that field. An `OutcomeError` joins the same branch, and the install takes
the error's own next action when it has one, else `ethos status` as today. No field is added.

**The bytecode repair is the only new next action.** Deleting bytecode is safe, since the manifest
never declares it and the interpreter writes it again only without `-B`. A changed or missing file
has no repair that ETHOS can name from the inventory alone, so it keeps today's next action.

## Risks / Trade-offs

- [The staging of a new runtime now names bytecode it finds] → Staging seals its tree first, so
  bytecode there is ETHOS's own fault; naming it helps the report, and the staging is removed on
  failure as before.
- [An `OutcomeError` with an empty observation reaches `hook install` from elsewhere] → The
  install adds `contract_observation: {}` and keeps `ethos status`; no reader depends on the field
  being absent.
- [A function's decision count moves past its pinned baseline] → The pin moves in the same commit,
  re-measured with the gate's own tool.
