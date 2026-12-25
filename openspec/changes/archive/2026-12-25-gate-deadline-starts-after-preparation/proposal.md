# Proposal

## Why

A gate's timeout is meant to bound the command's run, not the preparation that starts it. The
runner set its deadline before it prepared a Node attempt, so source observation, git reads and
spawn time came out of the command's budget. Under host load the preparation alone could use the
whole budget: the timeout reached `communicate` as zero, and the child's partial stderr was never
read. Proof 10 failed `tests/unit/adoption/quality/test_javascript_composition.py::test_native_timeout_retains_partial_output_and_owned_coverage`
for this reason, and the same defect would drop partial output from any timed-out gate whose
preparation was slow.

## What Changes

- The gate deadline starts after the Node attempt is prepared and just before `gate_attempt` runs
  the command.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: the gate timeout contract in `openspec/specs/kernel/spec.md` already speaks of an executed
gate exceeding its deadline; this only makes the implementation match it.

## Impact

`src/ethos/adapters/gates/runner.py` and one regression test in
`tests/unit/adoption/quality/test_javascript_composition.py`.
