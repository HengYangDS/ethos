# Proposal: git-read-cache-per-invocation

## Why

One CLI invocation today spawns hundreds of Git subprocesses, and the same read is often
queried again with the same arguments. Measured on 2026-12-07 by profiling
`tests/unit/cli/land/test_identity.py::test_identity_transition_is_explicit_and_target_scoped[accepted-sync-loss]`
on `77c197924`: 84 s for one case, 74.9 s of it inside 17 in-process `ethos` calls, and
2,767 child processes of which 3,111 were `git` runs at about 24 ms each. `git_common_dir` was
asked 536 times and `git_stdout` 821 times in that one case. The cost is process startup, not
work, and it is why the slowest 20 cases hold 1,301 s of the 2,367 s `unit-architecture` gate
and every full proof approaches or crosses the host's 40-minute report line.

## What Changes

- The Git adapter answers repeated identical read-only queries from one result within one CLI
  invocation: the same repository, argv and environment observe the value the first query read.
- The cache lives for one invocation only and is empty before the next, so no test, daemon or
  long-lived process can observe a read from an earlier invocation.
- Every effectful Git command ends the sharing: a query after a write or ref change re-executes,
  so the product's read-after-write checks keep their meaning.
- Read-only and effectful commands are declared, not guessed: a command joins the cache only by
  the adapter's own list, and anything else counts as an effect.
- The measured before and after values for the slowest cases and the `unit-architecture` gate are
  recorded in the Change and its design.

## Capabilities

### New Capabilities

None. The behavior belongs to the existing process-execution adapter.

### Modified Capabilities

`adapters` — one new requirement: repeated identical read-only Git queries within one CLI
invocation share one execution until an effect intervenes.

## Impact

- `src/ethos/adapters/repo/git.py` (the read path, the effect boundary and the declared
  read-only command list), and the invocation scope that the cache hangs on
  (`src/ethos/application/invocation.py`).
- No CLI option, document, workflow or contract changes; an invocation's observable results are
  unchanged because nothing is shared across invocations and effects end the sharing.
- Tests: a unit test that counts child processes for repeated identical reads and for a
  read after an effect, plus the measurement on the slowest integration cases.
- No data, tag, publication or proof path changes.
