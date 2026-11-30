# Proposal

## Why

V8 counts how often a block of JavaScript ran in a signed 32-bit integer, and the counter wraps: a
block that ran 2,200,000,000 times in one process is recorded with the count -2094967296 (Node
26.13.1, read on 2026-12-01). The JavaScript behavior gate validates every raw precise-coverage
file before it hands the files to c8, and its validator gives a range's count the type of the
range's two offsets, an integer that is not negative. A file with a wrapped count is therefore
refused as `javascript_native_coverage_invalid`, although it is what Node wrote.

A governed repository met this on 2026-12-01. One of the 1,386 raw files of one proof holds one
negative count, for a routine that ran more than 2\*\*31 times in one test process, and the gate
blocked the proof on that file alone.

## What Changes

- A count in a raw precise-coverage file is any integer. The two offsets of a range stay
  non-negative and ordered, and every one of the three stays a strict integer.
- A script ran when one of its counts is not zero. The gate read "greater than zero"; the reading
  moves to the module that owns the file's shape, so the meaning of a count is stated once.
- The gate parses each raw file once. It validated a file and then read and parsed it a second
  time with another parser; now the validation returns what the gate reads, from the bytes that
  the gate hashed.

Not breaking: the gate refuses nothing that it admitted before.

What stays: the raw files reach c8 unchanged, and c8 12 counts a branch whose count is negative as
not covered, so its branch figure is one branch low for each wrapped block. The figure is never too
high. The changelog entry says so.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes, so `skip_specs: true` applies.

## Impact

`src/ethos/repository/policy/quality_reports.py`,
`src/ethos/adapters/gates/javascript/behavior.py`, `CHANGELOG.md` and three test modules:
`tests/unit/repository/policy/test_quality_reports.py`,
`tests/unit/adoption/quality/provenance/test_public.py` and
`tests/unit/adoption/quality/test_javascript_composition.py`. A proof that held such a
file passes this gate once the repository's runtime carries the Change, if c8's own thresholds
hold with the lower branch figure.
