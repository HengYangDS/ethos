# Proposal

## Why

The owner directed on 2026-12-19, as relayed by a governed repository's session, that every
governed repository states positive contracts and that ETHOS guarantees it as a common mechanism.
A positive contract asserts the complete accepted set by equality: a closed set, an exact
allowlist, a positive equality or a declarative list. A reverse patch asserts, one item at a time,
that an old name, file, setting or behavior is absent or refused. The shared agent rules already
forbid reverse patches; repositories still accumulate them, because no shipped owner states the
principle or finds the pattern.

Measured on 2026-12-19 with a throwaway reading of five repositories' tracked tests: a negated
assertion whose quoted name no other tracked file outside the tests and the history holds, and no
other line of the same test file holds, appears 41 times in ETHOS, 73 in one governed repository,
29, 88 and 52 in three others. A sample of ten ETHOS cases held seven retired names (removed files,
retired gates, a former version, unconsumed keys) and three checks of a boundary or a behavior (a
private path prefix, a tool that an installer must not call, an interpreter's error message).

## What Changes

- The product design contract states the principle once, for code, tests, specifications,
  documents, configuration, deletions and migrations. Every agent reads it through the guidance
  that `ethos status` reports.
- The repository paradigm gains the obligation `positive-contract`. It reports a test file whose
  negated assertion names a value that the repository holds only in that assertion and its
  history, and it names the positive restatement as the repair.
- The obligation enters as reporting, as every new obligation does: its gaps do not block, so no
  verdict changes in any repository.
- ETHOS restates its own reported tests as positive contracts, so ETHOS itself reports none.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: a requirement that tests state positive contracts, reported and not
  blocking.

## Impact

- `src/ethos/contracts/paradigm/paradigm.toml`: the obligation, its reporting entry and its
  declared negation forms.
- `src/ethos/repository/paradigm/`: one module that finds the gaps, read by the paradigm report.
- `docs/governance/product-design-contract.md`: the principle.
- ETHOS's own tests that the obligation reports.
- Every governed repository sees the reported gaps under `reported_gaps` once it selects the
  release that carries this Change; nothing blocks. Arming the obligation is a later release's
  decision and is out of scope.
