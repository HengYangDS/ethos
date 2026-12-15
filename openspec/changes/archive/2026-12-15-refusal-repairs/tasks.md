# Tasks

## 1. Reproduce the five reported gaps at the accepted head

- [x] 1.1 Record each reported command form and its full result against `6903eb095`, in the lane's
      work notes beside the change: `ethos land --closeout` from the lane root (both next actions),
      `ethos lane retire landed` root form and branch form for one landed lane, `lane retire landed`
      on a lane with a `git init` scratch repository under `build/`, `lane prewrite` on a Change
      whose `proposal.md` lacks `Capabilities`, `lane format --check` on a Change's `design.md`.
      Done when all five results show the reported gap (or the report is corrected).
- [x] 1.2 Record which of the reported facts the code reads contradict: expected from the design's
      Context. Done when every difference between report and code is one line in the same note.

## 2. One verdict and one continuation for closeout and retirement

- [x] 2.1 Add regression tests, red for the reason stated: `land --closeout` from a lane root
      answers `accepted_root_required` and a continuation whose `--expect-head`, `--candidate-head`
      and `--root` are the accepted root's own coordinates; the retirement root form and branch
      form answer one verdict for the same lane, and each continuation is accepted by the next
      invocation. Done when both tests fail on the unmodified code with the reported mismatch.
- [x] 2.2 Compute the closeout continuation from the accepted root the gap names, with
      `ethos status --root <accepted root> --json` as the fallback when its coordinates cannot be
      read. Done when 2.1's closeout test passes and the focused closeout suite passes.
- [x] 2.3 Make the retirement root form a projection of the lane linked at that root: fold that
      lane's gaps, and carry `--branch` in the continuation. Done when 2.1's retirement test passes
      and `tests/unit` for `lane_retirement` passes.
- [x] 2.4 Run the closeout and retirement suites together and read the result: no other test
      changes verdict. Done when both pass in one run.
      375 passed in 485.35s at `f34778bbb` in one run over `tests/unit/lanes/retirement`,
      `tests/unit/cli/test_contracts_closeout.py` and
      `tests/unit/cli/test_lane_lifecycle_public_projection.py`, with this lane's own `.venv`
      (`uv sync --locked --offline`); the run's CPU time was 464.16s over 486.60s wall (0.95 cores).
      No test changed verdict.

## 3. The retirement snapshot follows Git's view of the worktree

- [x] 3.1 Add regressions, red: a lane holding `git init build/scratch` retires (no
      `retirement_nested_repository`); an empty `.git` directory under `build/` no longer refuses
      (closes `defects/empty-git-directory-refuses-lane-retirement.md`); a `.git` in a tracked path
      still refuses. Done when the first two fail and the third passes on the unmodified code.
- [x] 3.2 Skip the nested-repository refusal for a `.git` beneath an ignored path, reading the
      ignored directories once per snapshot; keep binding every entry for drift. Done when 3.1
      passes and the content suite passes.
- [x] 3.3 Read, not yet measured: whether receipt recovery's re-admission reads the same ignored
      view. Done when the note names the reader and its verdict.

## 4. Prewrite carries the template headings status computes

- [x] 4.1 Add a regression, red: `lane prewrite` on a Change whose `proposal.md` lacks
      `Capabilities` answers both `openspec_material_path_uncovered:<path>` and
      `openspec_template_heading_missing:<change>:proposal:Capabilities`. Done when it fails for
      the missing heading gap on the unmodified code.
- [x] 4.2 Append the template-conformance names of the uncovered Change to the prewrite report,
      from `openspec/template_conformance.py`, with the same next action. Done when 4.1 passes and
      the admission suite passes.
- [x] 4.3 Check the archive-binding path (`openspec/lifecycle/archive_binding.py`) for the same
      uncovered report; fix it the same way only if it is the same reader. Done when the note says
      which it is.

## 5. Active Change Markdown belongs to the repository's Markdown owner

- [x] 5.1 Add regressions, red: `format_ownership` assigns `prettier`/`native-formatter` to
      `openspec/changes/<active>/proposal.md` and `design.md`; `ethos lane format --check` on a
      Prettier-dirty Change file reports a formatting failure and not `source_format_other_owner`;
      an archived Change path stays `forbidden`; a still-other-owned explicit path's refusal names
      its `format_owner` and the command that checks it. Done when the first two and the last fail
      on the unmodified code.
- [x] 5.2 Narrow the `official-openspec` policy row to `openspec/config.yaml`,
      `openspec/specs/**` and `openspec/changes/*/.openspec.yaml`. Done when 5.1's first three
      assertions pass and `ethos prove --gate openspec` still passes.
      `.config/checks/format-selection/policy.toml` carries exactly those three path forms;
      5.1's assertions passed in the 96-case format batch, and the gate answers only
      `quality_obligation_unproven:behavior` and `:static-analysis`, as before.
- [x] 5.3 Name the owning formatter in every `source_format_other_owner` refusal. Done when 5.1's
      last assertion passes and the format-selection suite passes.
- [x] 5.4 Run `ethos lane format --check` over this Change's own three files. Done when it passes
      or its apply is run and the second check passes.

## 6. Defect records and the reporting session

- [x] 6.1 File the defects in `defects/`: two entries for the disagreeing continuations (closeout;
      retirement root form), extending `defects/next-action-repeats-refused-request.md`'s class;
      gap 3 noted in `defects/empty-git-directory-refuses-lane-retirement.md`; gap 4 noted in
      `defects/template-drift-prewrite-paths-uncovered.md`; one entry for the unchecked Change
      Markdown with D-4's decision. Done when each entry states the measurement, its date and the
      head it was read at.

## 7. Verification

- [x] 7.1 Run the repository's static checks and the gates the change touches (`format`, `openspec`,
      `lane` suites) at the lane head. Done when each reports pass, or its remaining gaps are
      listed in the change's notes.
      `lane format --check` passed after the product's own apply; `openspec validate --all`
      passed 61 items; `prove --gate openspec` keeps only the two quality obligations; the
      closeout-and-retirement combination passed 408 cases in 537.92s.

## Workflow follow-up

Everything below belongs after this archive, so no checkbox holds it: the archived head is the
one proven and landed, and the reply names the landing head.

- Tick each task as it completes; archive the Change; prove the archived head; land through the
  kit; publish dev and main on both peers; retire this lane.
- Run the full proof in one host ticket (`ethos host run --wait 14400`, START and DONE lines to
  the keeper) at the archived head, then land that head. Unproven at archive: the host's memory
  reading kept the ticket out of the queue (pressure level 2, 25.8 GiB of 26.6 GiB swap used, read
  2026-12-15 07:4x local).
- Answer the di-effect session `local_486b9c75-e59b-4daf-a186-87f2062c615a` with what was
  reproduced, what was fixed and the landing head.
