# Design

## Context

See the [proposal](proposal.md). `PAYLOAD_BUDGETS["help"]` was set from a measured help result
rounded up to a 16 KiB step. The measured `ethos lane --help --json` result is 50,397 bytes; the
root help result is 42,793 bytes and every other group help result is smaller.

## Goals / Non-Goals

Goals:

- `ethos lane --help --json` prints its direct commands in full within the declared `help` budget.

Non-Goals:

- Changing the command surface or renaming `lane restore-accepted`.
- Trimming help content, such as dropping `request_schema` or field titles.

## Decisions

1. Raise the `help` budget to 64 KiB and record the new measurement in the comment beside it. The
   earlier value followed the same rule, the measured result rounded up to a 16 KiB step; the lane
   group grew past 48 KiB as direct commands were added. The alternative, moving the command into a
   nested group, would rename the command or hide it under an unrelated group to save bytes.

## Risks / Trade-offs

- A bounded help result is now allowed up to 64 KiB instead of 48 KiB. The budget still bounds the
  frame; no result in the current catalog approaches it beyond the lane group.
