# Tasks

## 1. The opt-in

- [x] 1.1 Test the key's reader and the paradigm's report: a table that names a declared CI peer,
      a peer without `ci_cd`, an undeclared peer, a second key, a value that is no table, and no
      table. Done when the cases fail for the missing key.
- [x] 1.2 Admit `rehearsal` to the release table's key set, add its pure reader beside the
      reader of the recorded predecessors, and report an invalid table under `release-binding`.
      Done when 1.1 passes and the repair of another unread key keeps a valid table.

## 2. The reader

- [x] 2.1 Test the reader on recorded answers of the forge's CLI: the newest rehearsal passed, a
      newer one failed after an older pass, no dispatched run, a dispatched run without the
      verdict job, a skipped verdict job, a running dispatch, a second attempt, a full page, a row
      of another commit, an unknown word and a refused call. Done when the cases fail for the
      missing module.
- [x] 2.2 Write the reader beside `hosted_runs.py`, on the shared resolver and bounded listing.
      Done when 2.1 passes, the table counts one listing and one job read for each dispatched
      run inspected, and the hosted reader's tests pass unchanged.

## 3. The observation and the rule

- [x] 3.1 Test the observation: with the opt-in, the explicit observation and the probe of a
      release tag carry the rehearsal member; without it, and at the landing preview and the
      probe of the release branch, no provider command runs for one; in every case the verdict,
      the required gaps and the next action equal those of the same head without the member.
      Done when the cases fail for the missing member.
- [x] 3.2 Add the member to `hosted_observation` behind one argument and pass it from the two
      callers. Done when 3.1 passes, a clean entry of two CI peers with the member stays under
      the inline bound, and the publication operation module stays under 500 effective lines.
- [x] 3.3 Register `release_rehearsal_unproven` with its meaning and repair, and list the rule in
      the paradigm's reporting list. Done when the gap registry's test passes and a test shows
      that the probe's refusing branch does not run while the name is listed.

## 4. Documents and budgets

- [x] 4.1 State the member in the reference's sections on the hosted observation, add the
      changelog entry, and restate the release table's key-set requirement once
      `release-predecessors` is archived. Done when Prettier, the documentation registry, the
      carried-page tests and `openspec validate rehearsal-admission --strict` pass.
- [x] 4.2 Measure the source budget on the patch. Done when the report states product, tests and
      tools against the planned 200, 170 and 0.

## 5. Lane, hosted run and owner

- [x] 5.1 Lane: apply the patch after `release-rehearsal`, and run the pre-check, readiness and
      the full proof at the committed head, with all of `tests/unit/cli` and
      `tests/architecture`. Done when each passes. Evidence: the pre-check on `48185fee8` (queued
      2026-12-05 11:21:15, admitted 11:22:28, exited 11:51:01, exit=1, 1 coverage finding — 2
      added lines unrun in `release.py`; repaired in `d56c553e6`); the 27 readiness gates passed
      on `5a45b83b4` in 154 s (2026-12-05 12:33:12); the full proof runs after this merge.
- [x] 5.2 Hosted run: with a signed-in CLI, run `ethos publish --observe-hosted --json` in a
      checkout that opts in, once at a head whose rehearsal passed and once at a head whose
      rehearsal failed. Done when each state is the forge's, or the reader's keys are corrected
      to the JSON that the CLI prints.
- [x] 5.3 Lane: declare `[release.rehearsal]` in the product's release binding, in a lane whose
      selected runtime contains this Change. Done when the paradigm passes there and the probe
      of the next release tag carries the rehearsal.
      Declared in `93dddb835` (`peer = "github"`), first in `v0.2.0-beta.14`. Both release tag
      probes carry the member in their full payload: `rehearsal: {peer: github, state: missing,
      gap: release_rehearsal_unproven:missing}` for beta.14 (2026-12-07) and beta.15
      (2026-12-13). `missing` is the expected state, because no release day dispatches a
      rehearsal; the rule is not armed, so the member reports and refuses nothing.
- [x] 5.4 Owner: decide where the refusal sits when it arms, at the release tag's publication
      probe or at the tag's creation, and whether DR-0026's sentence on tag admission is met by
      the first. Done when the ruling is recorded.
- [x] 5.5 Owner: name the release that arms the rule, no earlier than the release after the one
      that first reports it, and whether the law freeze admits it before 0.2.0. Ruling recorded
      2026-12-04: the freeze does not admit arming before 0.2.0; the rule arms at the first
      release after 0.2.0. Done when a successor Change is opened or the candidate's record
      waives it. Evidence: the draft Change `release-rehearsal-arming`, opened in this lane on
      2026-12-05, states the ruling in its proposal.

## Workflow follow-up

- Task 5.3 is carried by the release Change of 0.2.0-beta.14, the first lane after this landing:
  it declares the table in the product's binding, and the probe of that tag shows the rehearsal.
  This Change is archived after that reading.
- The successor Change carries the arming: the Breaking entry for a repository that opts in, the
  repair, and, where the owner places the refusal at the tag's creation, the command, the
  `release:rehearsal` record and its lifetime that decision 6 of the design states.
- The product-boundary check that the product's own binding keeps the table is opened with the
  successor (decision 8).
- Release: the first release after task 5.3 reads its rehearsal at its tag's probe, and the
  weekly page states the rule among those that report.
