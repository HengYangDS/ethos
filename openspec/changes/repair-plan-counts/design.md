# Design

## Context

See [the proposal](proposal.md). `lane_result` takes a summary, and this command gave none.

## Goals / Non-Goals

**Goals:**

- A reader of the bounded result sees that there is work, and how much.

**Non-Goals:**

- Raising the bound, or keeping some of the edits on the screen.

## Decisions

- **Three counts in the summary.** They are read from the lists that the bound moves, so they agree
  with the file that holds them. Alternative: name the moved lists in the next action. Rejected,
  because the next action is a command to run.

## Risks / Trade-offs

- [A consumer that expects an empty summary] → The schema admits any object there, and no reader of
  this repository reads it.
