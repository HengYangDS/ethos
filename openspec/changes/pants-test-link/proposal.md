# Point the Pants test-goal source at the address Pants serves

## Why

The hosted `external-links` gate failed on `70ea91da5` (GitHub run 50327750253, 2026-12-18)
because one source link in `docs/research/foundations/execution.md` answers 404: Pants serves its
2.33 test-goal page at `https://www.pantsbuild.org/2.33/docs/python/goals/test` and answers the
same address with a trailing slash as not found. The link names an inspected source, so a reader
who follows it reaches no page, and the gate's failure hides any later broken link behind a known
one.

## What Changes

- The "Pants test batching, isolation and reports" source link drops its trailing slash. The page
  it names, its version and the sentence that cites it are unchanged.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes. The page is research evidence, not a governed contract.

## Impact

`docs/research/foundations/execution.md` only. No gap code, no schema, no gate or policy change;
the `external-links` gate's configuration and exclusions are unchanged.
