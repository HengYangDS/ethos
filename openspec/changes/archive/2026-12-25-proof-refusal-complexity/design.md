# Design

## Context

`_prove` held the refusal construction inline; the earlier change added a remediation payload
and a combined gap expression to it, and the decision-density test pins every function above
its threshold at its measured score.

## Goals / Non-Goals

**Goals:**

- `_prove` returns to its pinned complexity or below without changing any refusal.

**Non-Goals:**

- Changing a verdict, gap name, next action or data field.

## Decisions

- **Extract `refusal_result` into `report.py`.** The refusal names the first failing observation
  of the proof (resolution, audit or expected head); giving it one named builder beside
  `plan_refused_result` keeps `_prove` flat and `operation.py` within its size ceiling.

## Risks / Trade-offs

- [The pin must equal the measured score] → the test refuses both a grown score and a stale pin,
  so the baseline change is the measured 23.
