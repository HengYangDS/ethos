# Proposal

## Why

The owner set a constraint on 2026-12-25 20:33 (C-47): every ETHOS governed repository
that uses Python shall declare its version constraint as either `>= 3.12, < 3.15` or
`>= 3.14, < 3.15`. Under C-12 and C-46 this belongs in the paradigm as one rule enforced
by ETHOS, not in each repository's habit.

Current facts (纳管回流, 2026-12-25): of 20 governed repositories + ETHOS, 16 use Python;
15 comply (dmgr declares `>=3.12,<3.15`); only `web-ingestion-benchmark` declares
`>=3.14` with no upper bound. Its fix goes into that repository's first rebind Change
(纳管回流).

## What Changes

- Contract-document role: one paradigm rule (`repository-paradigm`) and its reference
  text: a governed repository (ETHOS included) whose `pyproject.toml` declares
  `project.requires-python` shall use exactly one of `>=3.12,<3.15` or `>=3.14,<3.15`.
  Any other form is reported; spaces around the comma are accepted.
- Base development role: the `status`/gate check that enforces the rule (separate
  assignment).
- Fleet: `web-ingestion-benchmark` is corrected in its first rebind Change (纳管回流); no
  other repository needs a change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`repository-paradigm` (Python version constraint). `skip_specs: true` while this is a draft.

## Impact

The paradigm rule text and reference; the `status`/gate check (base development role);
`web-ingestion-benchmark`'s `pyproject.toml` via its rebind Change.

## Preconditions

- Ordering: if the ETHOS `status` check refuses a non-compliant repository as soon as the
  rule lands, the check lands after `web-ingestion-benchmark`'s first rebind Change fixes
  its `requires-python`, or the check reports first and refuses later.
- Release window: lands after the `v0.3.0-beta.1` tag, as the other quality Changes.
