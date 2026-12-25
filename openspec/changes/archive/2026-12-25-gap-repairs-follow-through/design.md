# Design

## Context

The full proof of `gap-repairs-reach-the-reader` at `5bd1b2c33` failed two gates: the adapters
layer imported `remediation_data` from the application layer (`import-boundaries`), and the new
proof-plan regression imported underscore helpers from a sibling test module (`module-layout`).

## Goals / Non-Goals

**Goals:**

- The repair hints keep one owner below the application layer, and the proof-command fixtures
  have one shared, public home.

**Non-Goals:**

- Changing any verdict, gap name or next action.

## Decisions

- **`remediation_data` lives beside `remediation_for_gaps`.** Both build the same hint list, and
  `ethos.adapters.mutation.remediation.guidance` is below both callers that need them.
- **Fixtures live in `tests/support/proof_command.py`.** The repository already keeps shared test
  fixtures under `tests/support/` with public names; a private import from a test module is
  refused by the module-layout gate.

## Risks / Trade-offs

- [A rename touches every use in the long proof-command suite] → the names are public now and
  ruff checks every use.
