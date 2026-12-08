# Proposal

## Why

`ethos publish` reads each peer's ref once before its push and once after it. When that one read
exits non-zero, the publication ends unknown and does not go on to the next peer, although the push
may have taken effect. The known defect "A publication ends with an unknown outcome when the one
read after its push fails once" records this from 2026-11-26. On 2026-12-08, three of the fourteen
runs that read one governed repository's peer before 22:00 ended unknown with exit 128: a probe, an
apply before its push, and an apply after a push that had taken effect; the run three minutes after
the second failure read the same peer. The entry's workaround, to run the probe and the apply again,
depends on the next run's one read succeeding.

## What Changes

- A peer read that exits non-zero is read again, after pauses of 2, 4 and 8 seconds, while the pause
  still fits inside the declared Git bound (`timeout.git_seconds`, 30 seconds by default). The first
  read that succeeds is the observation. A peer that still refuses ends the observation as
  unavailable, as today, and the failure names how many reads were made.
- A read that times out, cannot start or returns a malformed advertisement is not read again: a
  timeout has spent the bound, and the other two are not transient.
- The same observer serves the exact-ref reads before and after a push and the namespace listings
  (proposal absorption, rebuild, the push check), so all of them gain the second read.
- The requirement "Remote publication observations preserve epistemic state" in
  `repository-governance` is restated: two scenarios state that one bounded observation may hold
  more than one read and a failure states its number of reads.
- The known defect entry closes, naming the release that ships this.

Not breaking: no verdict that passed becomes a refusal. A run that failed with an unknown outcome
may now pass; a peer that refuses every read gives the same result as before, at most 14 seconds of
pauses later for each peer read, and a publication reads each peer before and after its push.

Out of scope: retrying a push (its effect is a compare-and-swap that a repeat could misjudge); a
second read path such as a forge API; the reachability probe in the Git adapter, which reports an
advisory gap and is read again by its next run.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: the requirement "Remote publication observations preserve epistemic
  state" is restated.

## Impact

- Code: `src/ethos/adapters/mutation/publication/observation.py`; `src/ethos/adapters/process.py`
  names the enclosing command deadline (`command_deadline`).
- Tests: `tests/unit/cli/land/publication/test_namespace_listing.py` (a read again, its bound, the
  count of reads per failure kind), `tests/unit/cli/land/publication/test_admission.py` (its fault
  matrix repeats each fault and counts its reads),
  `tests/unit/cli/land/publication/test_recovery.py` (the read after a push refused once, then
  published), `tests/conftest.py` (the suite does not wait the pauses).
- Records: `defects/publication-ends-unknown-on-one-failed-read-back.md` closes; the changelog names
  the repair.
