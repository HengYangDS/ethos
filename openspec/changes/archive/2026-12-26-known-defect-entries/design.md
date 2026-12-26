# Design

## Context

See the [proposal](proposal.md). The defects register is `defects/`, read by
`defect-entries-check.py` and the release kit. Its entry form (owner D-55): YAML front matter with
`title`, `state`, `since` and `workaround`, then the report with the gap code, the cause and the
reporting session. The three entries record what was reported; each names its evidence.

## Goals / Non-Goals

Goals:

- Three entries that each state the observable failure, the gap code, the cause and the
  workaround taken.

Non-Goals:

- Fixing any of the three defects.
- Reclassifying or editing any existing entry beyond one cross-reference.

## Decisions

1. **The entry form follows the existing files.** No new fields; `tickets` is omitted.
2. **Three entries, not one.** The signature-repair mismatch on old coordinates, the expired
   unbound Lease row blocking landed retirement, and the help listing `--authorize` for the
   preview are three distinct causes with distinct gap codes.
3. **`since` names the released tag where the failure is known to exist.** The first two were
   reported on 0.3.0-beta.1 (the hook refuses backward moves and restore-accepted exists since
   0.2.0-beta.11; the release that reports this is 0.3.0-beta.1); the signature-repair report
   names 0.2.0, so its `since` is `v0.3.0-beta.1` for the released read. All tags resolve.

## Risks / Trade-offs

- The entries rest on another repository's report and on reading the current source; each says
  who reported it and at which head the code was read.

## Migration Plan

None.

## Open Questions

None.
