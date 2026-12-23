# Proposal

## Why

The review of 17 December left findings that waited for the 0.2.0 tag because each fix refuses
something that passes today. Six were still open on 23 December. Read again on the present code,
four are defects and two are not; this Change repairs the four.

The one with a measured cost is the full proof that keeps running after its lane can no longer
land. Of 107 full proofs between 21 November and 23 December, 13 were still running when
`candidate/dev` moved past their head, and they ran on for five hours in total.

## What Changes

- A full proof ends as `candidate_base_stale` when its lane's candidate moves past its head while
  its gates run. Today it asks only before it is admitted.
- A gate declaration with an empty name for its policy, profile, toolchain, execution mode,
  evidence class, tool adapter, network policy or version source, or an empty asset class or
  dimension, is refused by the model as the published gate schema already refuses it.
- A generator record without a SHA-256 digest admits no tracked script. Today a tracked script
  that cannot be read equals a record whose digest is empty.
- An allowed format root without a trailing slash admits that one file. Today `.gitlab-ci.yml`
  also admits `.gitlab-ci.yml.bak.yml`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `quality`: a running full proof stops when its lane can no longer land.

## Impact

`src/ethos/adapters/gates/runner.py` and `proof_slot.py`,
`src/ethos/application/proof/operation.py`, `src/ethos/contracts/gates.py`,
`src/ethos/repository/paradigm/scripts.py`, `tools/ci/format_selection.py`, their tests, the
`quality` delta and `CHANGELOG.md`. No gate that ETHOS declares today is refused by the stricter
model.
