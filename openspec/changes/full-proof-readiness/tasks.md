# Tasks

## 1. One completeness predicate

- [ ] 1.1 Add `complete_change` to `src/ethos/adapters/openspec/archive_readiness.py` and read it
      in the archive verb's readiness. Done when a test of the predicate covers a complete row, a
      row with a remaining task, two rows, no rows, no lifecycle and a row without tasks, was seen
      failing first, and the archive verb's tests pass without an edit.

## 2. The start of a full proof

- [ ] 2.1 Refuse generated residue in an executed full proof before the first gate when a planned
      gate runs the generated-artifacts provider, and note it in a preview with no gap. Done when a
      test plans every gate of `system/repository-gates.toml` and sees a root with a denied cache
      refused with the policy's gaps and a clean root pass, a preview of the same root holds the
      note and no gap, a proof operation with a refusing start calls no gate, and the mutations
      that drop either rule fail those tests.
- [ ] 2.2 Report the Lease note and name the renewal in the preview. Done when tests of the reader
      cover a Lease that ends before the horizon, one after it, an expired one, one without a time
      zone and a root that needs none, and a test of the proof operation sees the note with the
      verdict, state and gaps unchanged.
- [ ] 2.3 Report the archive note and name the archive in the preview. Done when a test of the
      proof operation sees the note and the archive preview in a preview, the note with the usual
      next action in an executed proof, no note for a Change with a remaining task or with no task,
      and a proof without `--full` reads no start.

## 3. The setgid case

- [ ] 3.1 Read back the mode in the case `(True, 0o2755, False)` of the retained-origins test and
      skip with its reason when the platform dropped setgid. Done when the case passes in a
      temporary directory that keeps the bit and skips in one under `/private/tmp`.

## 4. Documents and checks

- [ ] 4.1 State the start of a full proof in the gate runner page and add the changelog bullet.
      Done when both pass Prettier and the documentation registry.
- [ ] 4.2 Run the tests of the changed modules and of their importers, the architecture tests and
      the readiness gates, and measure each changed file against the code ceiling. Done when each
      result line is in the lane's record.
- [ ] 4.3 Answer one independent review of the whole change in code or in this design. Done when
      each finding has its answer.
