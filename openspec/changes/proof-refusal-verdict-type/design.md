# Design

## Context

`report_verdict` returns `Verdict`; passing the value through a `str` parameter widened it, and
the typing gate refuses the widened argument at the `EthosResult` constructor.

## Goals / Non-Goals

**Goals:**

- The typing gate passes with the same runtime behaviour.

**Non-Goals:**

- Any change to verdict values or refusal fields.

## Decisions

- **Annotate the parameter as `Verdict`.** The caller already holds a `Verdict`; the annotation
  states the contract the inline code had.

## Risks / Trade-offs

- [A future caller passes a plain `str`] → the typing gate names it at the call site.
