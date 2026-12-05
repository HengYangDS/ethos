# Proposal

## Why

`rehearsal-admission` reads the release rehearsal of a head and reports it. Its rule,
`release_rehearsal_unproven`, entered in the reporting state: the release lead's condition of
2026-11-17 was that the rule reports before it blocks and binds only a repository that opts in.
That Change left two questions to the repository's owner, who answered both on 2026-12-04. When
the rule arms, the refusal sits at the release tag's publication probe. DR-0029's law freeze does
not admit the arming before 0.2.0, so the rule arms at the first release after 0.2.0.

DR-0026's rule R4 says that tag admission requires the rehearsal's receipt. A refusal at the
probe does not meet that sentence by itself, since a tag that the probe refuses already exists.
The check at the tag's creation is offline and needs a stored record, which `rehearsal-admission`
did not build; decision 6 of its design states the record's contract.

## What Changes

- At the first release after 0.2.0 the rule leaves the paradigm's reporting list. The probe of a
  release tag then refuses a head whose rehearsal has not passed, in a repository whose release
  binding declares `[release.rehearsal]`. **BREAKING** for a repository that has opted in; a
  repository without the table is not read and not refused. The release entry states the repair:
  dispatch the rehearsal for the head, then observe again.
- A command in the hidden `release` group records a concluded rehearsal as a member of the
  predicate `release:rehearsal`, by the contract of that decision 6, and the tag's creation reads
  the record offline. That check reports for one release before it refuses.
- The product-boundary check that the product's own release binding keeps the table.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None while this Change is a draft, so `skip_specs: true` applies. Its delta arrives with its tasks.

## Impact

The paradigm's reporting list, the release tag's probe, the hidden `release` group, the
Attestation set and the requirements that `rehearsal-admission` added. The design of
`rehearsal-admission` estimated the record and its command at 205 to 315 product and 410 to 630
test line-equivalents; that figure is not measured. The refusal can stop only a repository whose
release binding declares the table.

Owner: the release lead. Next action: write the design with measured sizes once 0.2.0 is tagged.
Read again: at the cut of the first release after 0.2.0.
