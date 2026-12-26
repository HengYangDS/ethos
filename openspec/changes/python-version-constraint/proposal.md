# Proposal — WITHDRAWN

**Status: withdrawn on 2026-12-25 21:24; do not land.**

The owner corrected the reading of C-47: it is a configuration requirement for each
governed repository, not a rule to hardcode into the ETHOS base (product, paradigm default
rules or gates). Each governed repository with Python changes its own `pyproject.toml`
and `uv.lock` in its rebind Change, done by 纳管回流 (`web-ingestion-benchmark` in its
first batch). No ETHOS rule, gate or `status` check is added.

The earlier draft of this Change (commits `f55bf8a59`, `171edc844`, `fdaf650cc`) is
withdrawn with it; its review findings no longer apply. It was never landed to `dev`.

## Why

The owner set C-47 on 2026-12-25 20:33: every ETHOS governed repository that uses Python
declares its constraint as `>= 3.12, < 3.15` or `>= 3.14, < 3.15`. This was proposed as a
paradigm rule; the owner withdrew that reading at 21:24.

## What Changes

Nothing. The Change is withdrawn; no ETHOS rule, gate or spec delta is added.

## Capabilities

### New Capabilities

None; the Change is withdrawn.

### Modified Capabilities

None; the Change is withdrawn and declares no spec delta.

## Impact

None; nothing is implemented or landed for this Change.
