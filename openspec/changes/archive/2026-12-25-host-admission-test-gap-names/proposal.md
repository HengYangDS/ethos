# Proposal

## Why

The archived change `gap-repairs-reach-the-reader` renamed the refusal of a code quality axis
that the profile maps to no gate from `quality_obligation_unproven:<axis>` to
`quality_gate_undeclared:<axis>`, as the accepted command-plane spec now requires. The unit test
`test_host_admission_requires_committed_executable_source` still expected the old names, so the
behavior gate failed on it in proof 11.

## What Changes

- The test expects `quality_gate_undeclared:behavior` and `quality_gate_undeclared:static-analysis`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: the spec already states the new names.

## Impact

`tests/unit/cli/test_host_gate_proof.py`.
