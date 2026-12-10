# Design

## Context

See proposal.md - Why. Two facts of the source decide the entry's text:

- `resolve_node_package_supply` refuses with `node_package_supply_lock_mismatch` when the prepared
  tree's `.package-lock.json` disagrees with the repository's `package-lock.json`
  (`node_package_supply.py`, `_validate_complete_supply`).
- `_source_runtime` in the OpenSpec adapter calls that resolver inside `try:` and catches
  `ValueError:`, returning `None` (`src/ethos/adapters/openspec/cli.py:184`). `OutcomeError` is a
  `ValueError` subclass (`contracts/outcome.py:75`), so the refusal is dropped without a trace.

When `_source_runtime()` returns `None`, `openspec_base_command` falls through to the bundled
distribution entry and returns `None` when that too does not verify, and callers then name
`openspec_official_cli_missing` (`cli.py:394`, `governance.py:41`). Nothing in the result carries
the original gap.

## Goals / Non-Goals

**Goals:**

- The entry names what a person sees, why they see it, and what to do meanwhile, in the form and
  fields every other entry uses.

**Non-Goals:**

- Naming the repair's shape (re-raise, chain as cause, or add a gap) — that is the repairing
  Change's decision.
- Any test or checker of entries; none exists, as the form was set by `defect-entry-headers`.

## Decisions

**One entry, no product change.** The entry is the carrier the owner chose on 2026-11-19 for known
defects after beta.11; a repair is separate work. Alternative: fix the swallow in this Change;
rejected, because a defect entry records a state, and a repair needs the supply resolution's own
Change and proof.

**`since` is `v0.2.0-beta.1`.** `git blame` puts the `try/except` at `515d62905` (2026-09-03), and
`git tag --contains 515d62905` lists every `v0.2.0-beta.*` tag, so the defect has been in every
release of that line. The 2026-12-05 commit `27479f473` touched the same file but not these lines.

**The mechanism is stated, not just the symptom.** An entry that only says "the gap is wrong" leads
the next reader to the wrong layer. Naming the catch, the subclass relation and the fallback tells
them where to look, which is what this reader needed and did not have.

## Risks / Trade-offs

- [The entry names code lines that move] → It names the function and the mechanism, not a line
  number; a repair deletes the entry through `resolved-defects-leave`.
- [A reader takes `since` as proof of a hosted release] → The `since` field is the release whose
  source shows the defect, as every other entry's is.
