# Design

## Context

The review of `49ec1cb5b` (diff `e4a16722d..49ec1cb5b`) reported two Important and three Minor
findings; each has a smallest fix in the tests and the check.

## Goals / Non-Goals

**Goals:** the repair names the count; the specification states every exemption the check
applies; an invalid profile exempts nothing declared.

**Non-Goals:** no change to the ceiling, the parameter or the obligation's reporting state.

## Decisions

- The repair is `<dir> holds <count> files directly; split it by capability into
  subdirectories, each holding at most <ceiling> files`; for the repository root, `<dir>` is
  `the repository root`.
- The decisions home is exempted only when the profile declaration is readable, so an invalid
  profile does not exempt a default path the repository may not use.
- When the obligation is later armed, a staged-file admission check is added beside it, as
  `code-size` has `staged_size.py`; this change keeps the reporting state.

## Risks / Trade-offs

- The repair wording changes; no test outside this change reads it.
