# Design

## Context

`test_host_admission_requires_committed_executable_source` declares a script gate policy whose
profile maps no gate for either code quality axis. Since `gap-repairs-reach-the-reader`, the
policy reports such an axis as `quality_gate_undeclared:<axis>`.

## Goals / Non-Goals

**Goals:**

- The test asserts the gap names the accepted spec requires.

**Non-Goals:**

- Any change to product code.

## Decisions

- **Update the expectation only.** The product behaviour matches the spec; the test is stale.

## Risks / Trade-offs

- None: the other tests that mention `quality_obligation_unproven` cover mapped gates or pass
  synthetic gap names, and pass.
