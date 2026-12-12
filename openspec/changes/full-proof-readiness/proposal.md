# Proposal

## Why

A full proof of ETHOS runs for 37 to 41 minutes, and a governed repository's proof waits in the
host queue before it starts. Six full proofs ran in one ETHOS lane on 2026-12-11 and 2026-12-12;
four of them were spent on causes that a check of seconds could have named before the first gate:

- A `.pytest_cache` that a bare test run left at the root was refused by the `repository-audit`
  gate about a minute into the proof. The proof's preflight reads the repository audit, which does
  not run the generated-artifacts provider; only the gates `repository-audit` and
  `generated-artifacts` run it.
- The lane's Lease ended inside a proof. Every gate passed and the Attestation was not issued
  (`work_lane_lease_expired`). Nothing compared the Lease's end with the proof's length when the
  proof started.
- The lane's content was landed while its Change had every task ticked and was not archived. The
  archive commit then needed a proof of its own and a second landing. Archiving first would have
  made one proof enough.
- A case of `tests/unit/repository/test_paradigm_retained_origins.py` assumes that `chmod` keeps
  the setgid bit. macOS drops the bit when the user is not in the directory's group (a temporary
  directory under `/private/tmp`, group `wheel`), so `unit-architecture` failed for a reason that
  is not the product's.

## What Changes

- A full proof, previewed or executed, runs the generated-artifacts policy before its first gate
  and before it asks for admission whenever a planned gate declares that provider. When the
  policy refuses the tree, the proof refuses with the policy's own gaps and runs no gate.
- A full proof reports a note when the lane's valid Lease ends before the admission bound plus the
  longest deadline of its planned gates has passed. Its preview then names the Lease renewal as
  its next action.
- A full proof reports a note when its bound Change has every task done and is not archived. Its
  preview then names that Change's archive as its next action.
- The archive verb and the proof read a Change's completeness from one predicate.
- The setgid case of the retained-origins test reads back the mode it set and skips, with its
  reason, where the platform dropped the bit.

Not breaking. The residue refusal arrives earlier with the codes that the gates give on the same
tree, so no tree that a full proof passes today is refused. The two notes change no verdict, state
or required gap; the Lease note is not a refusal because DR-0029's law freeze admits no new
refusal rule before 0.2.0 without the owner's word.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `command-plane`: three new requirements:
  - `A full proof refuses generated residue before its gates`
  - `A full proof notes a Lease that ends inside it`
  - `A full proof notes a complete Change that is not archived`

## Impact

- `src/ethos/application/proof`: one new module for the start of a full proof, two calls in the
  proof operation, and the proof's next actions moved from `operation.py` to `report.py`. `src/ethos/adapters/openspec/archive_readiness.py` gains the completeness
  predicate, which `src/ethos/adapters/mutation/lane_lifecycle/archive/command.py` reads. The
  retained-origins test, the gate runner page and the changelog.
- Not here: a refusal for the Lease, which needs the owner's word under DR-0029; the same archive
  note in `ethos land`'s preview; a check of the temporary directory's group, which the test now
  reads for itself.
