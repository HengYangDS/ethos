# Reproduced results at the accepted head 6903eb095

Read 2026-12-14, from the reported command forms, at the accepted head `6903eb095`; each line says
what the command answered and which reader produced it.

1. `ethos land --closeout` from a lane root answered `accepted_root_required`, and its two entries
   disagreed: `next_action` was `ethos land --closeout --expect-head <lane head> --root <accepted
root> --json` (refused by the accepted root in turn), while `data.closeout_bootstrap.command`
   named the accepted root and ran. Reader: `application/land/closeout.py::closeout_resolution`.
2. `ethos lane retire landed` root form answered a pass and a continuation without `--branch`; the
   branch form answered `retire_branch_required` for the same lane, and its apply retired it. The
   root form read no lane: `linked_admission.landed_gaps()` folds a lane's gaps only `if branch and
lanes`, and `retirement_target()` takes `lanes[0]`.
3. `ethos lane retire landed` on a lane holding `git init build/scratch` answered
   `retirement_nested_repository`; the same `.git` under an ignored path is absent from
   `unreviewed_content()`, so the review showed nothing to delete and the snapshot refused anyway.
4. `ethos lane prewrite` on a Change whose `proposal.md` lacks `Capabilities` answered
   `openspec_material_path_uncovered:<path>` with `next_action: openspec new change <name>`, while
   `ethos status --json` on the same head already named
   `openspec_template_heading_missing:<change>:proposal:Capabilities`. A second measurement this
   session: without `--change` the same refusal appears for a product path even though the active
   Change exists and `--change refusal-repairs` admits the same path.
5. `ethos lane format --check` on a Change's `design.md` answered `source_format_other_owner:<path>`
   with `files=0`; the `official-openspec` policy row claimed every path under
   `openspec/changes/*/**`. Measured again this session: `ethos lane format --check --actor <id>` on
   the same path passes now that the row is narrowed, and `lane format --apply --authorize
--expect-head 6903eb095 --actor <id>` on a product path passes with no `--change`, so the
   earlier report that the apply is refused by prewrite is corrected here.

## Where the report and the code read differently

- The closeout report said the next action runs from the lane; the code's second entry
  (`closeout_bootstrap`) already names the accepted root, so one of the two was right.
- The retirement report said the root form reads another lane; the code folds no lane at all in
  the root form, and `lanes[0]` is its authority when it applies.
- The snapshot report said the review hides ignored residue; the review hides it by design
  (`unreviewed_content` lists untracked paths), and only the snapshot refused.
- The prewrite report said the answer is shortened; the code also emits a next action that would
  create a second Change, which the report had not named.
- The format report said Change Markdown is another owner's; the policy row did claim it, and the
  `markdownlint-cli2` row declares Prettier as the formatter for `.md`.

## Readers checked, read at `6903eb095` on 2026-12-14

- Task 3.3, receipt recovery's re-admission: `effects.admit_reviewed_content` re-reads the same
  reader — `verify_reviewed_content`, whose `_snapshot` asks `_ignored_directories`. Recovery sees
  the ignored view the removal binds, so no second path needed a change.
- Task 4.3, the archive-binding path: `archive_binding.archive_material_scope` compiles its
  coverage from completed source values and never reads admission authority, so it is not the
  same reader as `admission/current/resolution.material_scope`; left as it is.

## Static checks at the lane head, read 2026-12-15 local

- `ethos lane format --check --root . --actor <id>` passed with no required gaps, after the four
  drifted files were rewritten by the product's own renderer.
- `openspec validate --all` passed: 61 items, 0 failed.
- `ethos prove --gate openspec` blocks on `quality_obligation_unproven:behavior` and
  `quality_obligation_unproven:static-analysis` only; its paradigm and OpenSpec readings pass,
  including `repository_paradigm_code_size` after `application/land/continuation.py` took the
  continuation owner out of `closeout.py` (464 and 52 effective lines).
- The closeout and retirement suites ran together once at `f34778bbb` in this lane's own venv:
  375 passed in 485.35s (CPU time 464.16s over 486.60s wall, 0.95 cores), with no other test
  changing verdict.

## Test environment in a worktree, read 2026-12-15 local

- Four `test_killed_release_recovers_exact_native_objects` cases failed in this lane and pass in
  the accepted root. The cause, read in the code and reproduced: `kill_after_marker` in
  `tests/support/subprocesses.py` starts its child with `-I`, so `PYTHONPATH` is ignored and
  `import ethos` resolves through the interpreter's editable path. A run made with the accepted
  root's `.venv` therefore imports the accepted source in that child while the test process
  imports this lane, and the hook runtime the fixture installed answers another build
  (`write_admission_not_armed:runtime_build_stale`).
- A clean detached worktree at `f34778bbb` failed the same way with the accepted venv, so neither
  a dirty tree nor this Change's code causes it. With this lane's own environment
  (`uv sync --locked --offline`), the four cases pass: 4 passed in 44.97s.
- The proof syncs its own environment per attempt (`_behavior_evidence` sets
  `UV_PROJECT_ENVIRONMENT` and runs `uv sync --locked --offline`), so it reads this lane's source
  and is not affected.
