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
inventories the runtime and, when it differs from the declared files, raises an `OutcomeError` whose
outcome is the gap `hook_runtime_payload_mismatch` and whose observation is `{runtime, unexpected,
missing, changed, counts}`. Selection and materialization call it instead of comparing two
inventories themselves. `OutcomeError` is already the contract for a refusal that carries data
across an exception, and it is a `ValueError` whose message is its leading gap, so every `except
ValueError` and every comparison of the message keeps working. Alternative: a new exception type
with its own fields; rejected, since `OutcomeError` already carries an outcome and an observation
and readers know it.

**One walk lists the files and the bytecode.** `runtime_payload_inventory` hashes the files and
lists each `__pycache__` directory as one path, without descending into it, and each stray `.pyc`
file. The payload check adds the bytecode to the unexpected paths and compares the files with the
manifest, so an image with bytecode and a damaged file names both. `runtime_file_inventory` keeps
its plain refusal for bytecode, as before this Change: staging calls it, and a staging tree with
bytecode is ETHOS's own fault whose directory is removed on failure, so a repair aimed at it would
mislead; the Node supply's cache comparison calls it too and is left as it is. An unreadable or
unsafe entry stays a plain mismatch with no paths, since its cause is not a list of files. The walk
saves the memo of the digests it computed whether or not it found bytecode, as a clean walk does.

**Each list is sorted and cut at 20 paths; the counts are full.** An image with thousands of
bytecode files would otherwise make one refusal thousands of lines long; the first 20 paths and
the counts are enough to repair it.

**`hook install` reuses `contract_observation`.** The install already copies an activation error's
observation to that field. An `OutcomeError` that carries an observation joins the same branch, and
the install takes the error's own next action whenever it has one, else `ethos status` for an error
that carries an observation, as today. No field is added, and the field stays absent when there is
no observation.

**The bytecode repair is the only new next action, and only alone.** It names the deletion of every
`__pycache__` directory and `.pyc` file below the runtime, with the path quoted for a shell, not
only the listed ones: the list stops at 20 and one run without `-B` leaves one directory per
package. Deleting bytecode loses no declared file, since the manifest never declares it; and in a
sealed image whose directories cannot be written, the interpreter cannot have written bytecode
either (inferred, not tested). When anything else differs the refusal names no repair, since a
changed or missing file has no repair that ETHOS can name from the inventory alone; it keeps today's
next action.

## Risks / Trade-offs

- [A cache comparison of the Node supply meets bytecode] → It refuses with the same plain
  `hook_runtime_payload_mismatch` as before this Change and names no path; whether bytecode can be
  written there was not checked. Naming it is a later repair of that comparison.
- [The walk now hashes every file of an image that holds bytecode] → It used to stop at the first
  bytecode path; it now finishes to name the other differences, and a later walk of the same files
  can take their digests from the memo.
- [Another refusal on the install path names its own next action] → The install would show it
  instead of `ethos status`. On dev 1b38ef741 no refusal under `adapters/repo` or
  `application/hook` carries a next action except the payload check, so every other result keeps its
  next action.
- [A function's decision count moves past its pinned baseline] → The pin moves in the same commit,
  re-measured with the gate's own tool.
