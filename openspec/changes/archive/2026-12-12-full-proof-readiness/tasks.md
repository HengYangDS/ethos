# Tasks

## 1. One completeness predicate

- [x] 1.1 Add `complete_change` to `src/ethos/adapters/openspec/archive_readiness.py` and read it
      in the archive verb's readiness. Done when a test of the predicate covers a complete row, a
      row with a remaining task, two rows, no rows, no lifecycle and a row without tasks, was seen
      failing first, and the archive verb's tests pass without an edit.
      (Seen failing first on the missing import; at `eae155cf3` the 6 cases of the predicate pass,
      among them a row without tasks, and the archive verb's tests pass unedited in the run of task
      4.2.)

## 2. The start of a full proof

- [x] 2.1 Refuse generated residue in an executed full proof before the first gate when a planned
      gate runs the generated-artifacts provider, and note it in a preview with no gap. Done when a
      test plans every gate of `system/repository-gates.toml` and sees a root with a denied cache
      refused with the policy's gaps and a clean root pass, a preview of the same root holds the
      note and no gap, a proof operation with a refusing start calls no gate, and the mutations
      that drop either rule fail those tests.
      (At `eae155cf3` `test_the_registrys_own_spelling_reaches_the_residue_policy`,
      `test_a_preview_notes_residue_and_names_its_removal` and `test_a_refused_start_runs_no_gate`
      pass; with the executed-only rule or `identity_providers` dropped, 3 cases fail. A preview of
      the lane with a root `.pytest_cache` held the note and only `full_proof_requires_execute`.)
- [x] 2.2 Report the Lease note and name the renewal in the preview. Done when tests of the reader
      cover a Lease that ends before the horizon, one after it, an expired one, one without a time
      zone and a root that needs none, and a test of the proof operation sees the note with the
      verdict, state and gaps unchanged.
      (At `eae155cf3` the 6 cases of `test_a_valid_lease_that_ends_inside_the_horizon_is_noted`, the
      horizon case and `test_a_start_note_keeps_the_decision` pass.)
- [x] 2.3 Report the archive note and name the archive in the preview. Done when a test of the
      proof operation sees the note and the archive preview in a preview, the note with the usual
      next action in an executed proof, no note for a Change with a remaining task or with no task,
      and a proof without `--full` reads no start.
      (At `eae155cf3` the 4 cases of `test_a_complete_change_names_its_archive`, the ordering case
      and `test_a_proof_that_is_not_full_reads_no_start` pass; at `97cceea44`, with the operation's
      wiring removed, the operation cases failed.)

## 3. The setgid case

- [x] 3.1 Read back the mode in the case `(True, 0o2755, False)` of the retained-origins test and
      skip with its reason when the platform dropped setgid. Done when the case passes in a
      temporary directory that keeps the bit and skips in one under `/private/tmp`.
      (The case skips with its reason under a base temporary directory in `/private/tmp`, group
      `wheel`, and the 13 cases pass under the default temporary directory.)

## 4. Documents and checks

- [x] 4.1 State the start of a full proof in the gate runner page and add the changelog bullet.
      Done when both pass Prettier and the documentation registry.
      (Prettier, markdownlint and Vale report nothing on the page, the changelog and the Change; the
      28 readiness gates of `eae155cf3`, documentation gates among them, pass.)
- [x] 4.2 Run the tests of the changed modules and of their importers, the architecture tests and
      the readiness gates, and measure each changed file against the code ceiling. Done when each
      result line is in the lane's record.
      (At `eae155cf3`, under host tickets: the readiness gates pass, 28 of 28; 80 test modules that
      import a changed module or run a proof, 2059 passed and 1 failed,
      `test_land_closeout_defers_control_replacement_without_signed_receipt`, which passes alone and
      in two runs of its module and whose path reads no changed behaviour; at `97cceea44` the
      architecture tests passed, 339 and 1 skipped. Largest changed file: `runner.py`, 498 effective
      lines.)
- [x] 4.3 Answer one independent review of the whole change in code or in this design. Done when
      each finding has its answer.
      (One independent reader reviewed `cdd18652f..97cceea44`: one defect, a preview gap that
      `ethos land` would read as a refusal, and seven risks and nits; `eae155cf3` answers each in
      code or in the design.)
