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
  the generated artifacts that ran. It reads it from a second parse: the gate validates a file's
  bytes with Pydantic's JSON parser and keeps their hash, then reads the file from disk again and
  parses it with `json.loads`. The same second read names the test-runner scripts in the raw files
  of an outer attempt.
- c8 12.0.0, with v8-to-istanbul 9.3.0 and istanbul-lib-coverage 3.2.2, was given one raw file
  three times, with three counts for one block. With 10 it reports 4 of 4 branches, with
  -2133481790 it reports 3 of 4, and with 2161485506 it reports 4 of 4. Lines, statements and
  functions are the same in all three.
- No accepted requirement states the shape of a raw file, and no test held one: the validator ran
  only on the output of a real, short test.
- Three sentences of the gate had no test: that a script counts as run only when a counter says
  so, that the raw files are the same after c8, and that the raw files of an outer attempt name no
  test-runner script. No test named the gap `javascript_generated_input_unexecuted` or
  `javascript_native_coverage_input_changed`, and the one expectation of
  `javascript_native_events_incomplete` comes from a missing journal. In a scratch copy, a change
  to each sentence passed the gate's tests that were run against it: `test_behavior.py`,
  `test_node.py` and `test_javascript_composition.py`, and for the first sentence the provenance
  test of generated inputs.

## Goals / Non-Goals

Goals:

- The gate admits what Node writes, and names a script as run when one of its counters moved.
- The meaning of a count is stated once, in the module that owns the file's shape.
- The gate reads from a raw file only the bytes that it validated and hashed.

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
2. **One parse, and the reading lives with the shape.** `validate_node_precise_coverage` returns
   each script's URL with whether it ran, from the bytes that it validated. The gate hashes and
   validates each raw file once and reads no file a second time for its scripts. Before, the shape
   had one owner and the meaning of a count another, and the meaning was read from the second
   parse. The two parsers agreed on every input tried on 2026-12-01 (a repeated key, where both
   keep the last value, and a count of 2\*\*80), but nothing made them agree, and the second
   read was not bound to the hash. That weighs more with this Change: "greater than zero" raised
   on a value that is not a number, where "not zero" would read it as run. Alternative, not
   taken: a public function that reads one validated script. The gate would call it on the output
   of the second parse, so that its argument was validated would be a convention.
3. **c8 keeps reading the raw files.** The gate conserves c8's own counts and thresholds, and the
   raw files are evidence that must not change. A corrected copy for c8 would be a second reading
   of a native format inside ETHOS. It is not built. Where it would join: the directory that
   `_observe_coverage` gives to `c8 report`.
4. **A count is a strict integer of either sign and of any size, and it is present.** Tried on
   2026-12-01 with Pydantic 2.14.3: the validator refuses `1.0`, `1.5`, `1e3`, `true`, `"1"`,
   `null` and a range without a count, and admits -5 and 2\*\*80. The validator is the only
   reader of a count in `src/ethos`, so no other code assumes that a count is not negative.
5. **The three sentences get their tests.** A generated input whose counters all read zero is
   unexecuted, a raw file that differs after c8 is `javascript_native_coverage_input_changed`, and
   an outer command that ran Node's test runner without the gate's reporter is
   `javascript_native_events_incomplete`. Each runs real Node, because the sentences are the
   gate's and its entry is the public provider.

## Risks / Trade-offs

- A repository at its coverage threshold can fail c8's check by one branch for each wrapped block.
  The failure is then c8's own, `javascript_coverage_failed` with c8's figures, and no longer an
  invalid input.
- A block that ran exactly a multiple of 2\*\*32 times would read as not run. No reading tells it
  from a block that never ran.
- The tests write the raw file themselves. A real wrap takes about nine seconds of one core, so it
  was run once through the gate at the lane's head and is not a test.
