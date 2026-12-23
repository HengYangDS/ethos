# Design

## Context

See [the proposal](proposal.md). `contracts/codes/gaps.toml` registers 1,747 codes, 34 of them
with a `repair`. `repair_for` reads it, and nine places call it or its remedy helper, each for one
gap. Every command prints through `surface/cli/output.py`, and the MCP server returns results
through `application/result_projection.py`.

## Goals / Non-Goals

**Goals:**

- A refused caller, person or agent, reads what to do beside what is wrong.
- One source for that text: the registry.

**Non-Goals:**

- A repair for every code. A code gets one where a fixed step exists, when a reader was stopped.
- Changing any command's next action, which names one step for this case; the repair is the code's
  general step.

## Decisions

- **The projection adds it, not each command.** `with_repairs` joins `with_runtime` in the module
  that the CLI and the MCP server share. Alternative: each command fills it in, which is how most
  commands came to leave it out.
- **It travels as a diagnostic note.** `diagnostics` is an open list of objects in schema version 3,
  and a note moves no verdict. `kind` is `repair`, so the human output can tell it from other
  notes, which it does not print. Alternative: a new field, rejected because the schema is closed
  and its version would have to rise for text.
- **One note for each code.** A proof can list one code for forty files; the step is the same.

## Risks / Trade-offs

- [A repair with a placeholder such as `<head>` stands beside a next action that has the value] →
  both are printed; the next action stays last and is the one to run.
- [A long result grows] → at most one line for each distinct code, and 37 codes have one.
