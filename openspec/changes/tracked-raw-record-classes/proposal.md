# Proposal

## Why

The owner said on 2026-11-26 (R-40) that tracked parts of every governed repository should not
hold raw working records, approved redesign option B on 2026-11-26, and asked that every
governed repository be repaired systematically. Surveys found raw working records (owner words
with clock times, item numbers, session names and ids, local paths, reviewer prose) tracked in
all surveyed repositories, ETHOS included.

The shared rule sentence was approved and entered the shared rules; ETHOS's paradigm already
forbids execution history in OpenSpec proposal, design and tasks. What is missing is the
paradigm's classification of record classes, a report-first content check, a native authorized
rewrite of archived Changes, and a home for reviews outside the tree (semantic-assurance
Attestations).

## What Changes

- A paradigm rule names where each class of record belongs and what is never tracked.
- A content check reports, then refuses, the tracked classes; the rewrite path for archived
  Changes goes through the native command with its authorization and Attestation.
- Reviews are held outside the tree as semantic-assurance Attestations.
- Each governed repository cleans its own tree from ETHOS's report; this Change lands the rule
  text first, and the check and rewrite are product code for the base development role.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`repository-governance` and `repository-paradigm` (record classes, tracked-content check).
`skip_specs: true` while this is a draft.

## Impact

The paradigm classification, product checks and the archive rewrite command with their tests.
The fleet-wide cleanup of each repository stays with that repository's session.
