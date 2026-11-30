# Design

## Context

The JavaScript behavior gate runs the repository's tests under `NODE_V8_COVERAGE`, validates each
raw file that Node wrote (`validate_node_precise_coverage`), names the scripts that ran, and hands
the files to `c8 report`. It requires the files to be the same afterwards: a changed raw file is
the gap `javascript_native_coverage_input_changed`.

Read on 2026-12-01 at `aaaf28eff`:

- Node 26.13.1 records a block that ran 2,200,000,000 times in one process with the count
  -2094967296, which is 2,200,000,000 - 2\*\*32. The counter is a signed 32-bit integer and wraps.
- The validator gives the two offsets and the count of a range one type, a strict integer that is
  not negative. With one such block in its tests, a repository's gate blocks with
  `javascript_native_coverage_invalid` as its only gap.
- The product reads a count at one place: per script, "one count is greater than zero", to name
  the generated artifacts that ran.
- c8 12.0.0, with v8-to-istanbul 9.3.0 and istanbul-lib-coverage 3.2.2, was given one raw file
  three times, with three counts for one block. With 10 it reports 4 of 4 branches, with
  -2133481790 it reports 3 of 4, and with 2161485506 it reports 4 of 4. Lines, statements and
  functions are the same in all three.
- No accepted requirement states the shape of a raw file, and no test held one: the validator ran
  only on the output of a real, short test.

## Goals / Non-Goals

Goals:

- The gate admits what Node writes, and names a script as run when one of its counters moved.
- The meaning of a count is stated once, in the module that owns the file's shape.

Non-Goals:

- A corrected count for c8. See decision 3.
- How often a wrapped block ran. Nothing in the product needs the number.
- A report to the projects that own the counter and the branch figure. That is a public post, and
  it is decided apart from this Change.

## Decisions

1. **A count is an integer, and only zero says "did not run".** The counter wraps, so a count is
   known modulo 2\*\*32. A count that is not zero proves that its range ran; no reading recovers
   how often. Alternatives, not taken:
   - Reading a negative count as the count plus 2\*\*32. That is true after one wrap only.
   - A bound of 32 bits on the count. A count above 2\*\*31 - 1 passes today; the bound would
     refuse it, and the release law admits no new refusal before 0.2.0.
2. **The reading lives with the shape.** `node_script_ran` in `repository.policy.quality_reports`
   reads one validated script; the gate calls it. Before, the gate indexed the raw structure
   itself, so the shape had one owner and the meaning of a count another.
3. **c8 keeps reading the raw files.** The gate conserves c8's own counts and thresholds, and the
   raw files are evidence that must not change. A corrected copy for c8 would be a second reading
   of a native format inside ETHOS. It is not built. Where it would join: the directory that
   `_observe_coverage` gives to `c8 report`.

## Risks / Trade-offs

- A repository at its coverage threshold can fail c8's check by one branch for each wrapped block.
  The failure is then c8's own, `javascript_coverage_failed` with c8's figures, and no longer an
  invalid input.
- A block that ran exactly a multiple of 2\*\*32 times would read as not run. No reading tells it
  from a block that never ran.
- The tests write the raw file themselves. A real wrap takes about nine seconds of one core, so it
  was run once through the gate at the lane's head and is not a test.
