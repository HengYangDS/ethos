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
- Review fix 8 had pushed `adapters/openspec/lifecycle/scope.py` to 501 effective lines, which the
  paradigm measure refuses at 500; moving `inside_active_change` beside `active_change_root` in
  `repository/openspec/identifiers.py`, where the Change-root grammar owns it, left the two files
  at 39 and 499 effective lines and the gate back to the same two obligations.
- The closeout and retirement suites ran together once at `f34778bbb` in this lane's own venv:
  375 passed in 485.35s (CPU time 464.16s over 486.60s wall, 0.95 cores), with no other test
  changing verdict.

## Archive preparation, read 2026-12-15 local

- `openspec instructions archive --change refusal-repairs` asks that each durable cross-Change
  ruling in the design move to its owner before the archive. None remains here: D-1's continuation
  owner is `application/land/continuation.py`, which now computes it; D-2's rule is stated where
  the snapshot applies it; D-3's names come from `openspec/template_conformance.py`; and D-4 is
  carried by the format-selection policy row and `format_selection._assignment`'s archive forcing.
  The design keeps their reasons as history.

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
- The same gap appears when the tree is edited while a run is in progress. `_invoking_build` is
  observed once per process (`invocation_fact`) while each hook subprocess recomputes it, so a
  fixture runtime installed before an edit answers another build afterwards. Two runs of the
  four-file closeout-and-retirement combination failed 10 and then 8 closeout cases for this
  reason; the same combination over an untouched tree passed, 408 passed in 537.92s.

## Independent review, answered 2026-12-15 local

`ocr` ran over `6903eb095..9cec77e` and returned nine comments (`execution_status: failed` with
`analysis timed out`, so the review is partial; it reruns after these repairs). Eight describe
real defects and are answered here; the ninth is a false positive.

1. `lane_branch_at_root` accepted any topic branch in the branch form but only a `work/` lane in
   the root form, so one lane got two verdicts (D-1). Both now judge `policy.is_topic_branch`
   alone. Regression: `test_a_landed_root_form_retires_the_topic_checked_out_there` retires a
   `topic/absorbed` lane from its own root.
2. `accepted_closeout_command` loaded the lane root's policy for the accepted root's coordinates.
   It now loads `load_branch_role_policy(accepted_root)`, the same source
   `closeout_bootstrap_package` reads. In today's paradigm the release binding declares only the
   mirror, so no branch role changes with it and the defect is not observable from a test.
3. `accepted_root_required` was tested after `candidate_diverged_from_accepted`, so a lane that
   had not landed (both gaps, reachable and reproduced) was answered with the lane-root refresh
   command. The accepted-root branch now comes first. Regression:
   `test_a_lane_root_with_a_diverged_candidate_names_the_accepted_root_first`.
4. An explicitly requested path with no formatter suffix raised a bare `ValueError`, so a
   `uv.lock` or `.png` request named no owner. `_other_owner_refusal` now reports the declared
   owner and its check; a path no declaration selects keeps the bare refusal. Regression:
   `test_a_requested_unsupported_path_names_its_declared_owner` (`uv.lock` → `uv`, `uv lock
--check`).
5. `retire_landed` matched the lane against `request.branch`, which is `None` in the root form.
   It now uses `report["branch"]`, as `retire_superseded` does, so `selected_branch` and
   `selected_retire_ready` describe the lane the report names (checked by test 1's assertions).
6. An archived carrier's assignment forced `format_owner = "immutable-carrier"` and
   `mutation_policy = "forbidden"` but kept the matched row's `format_check`, so the refusal named
   `ethos lane format --check` — the command it had just refused. `_assignment` now gives an
   immutable carrier its owner's read-only `validation_command`, declared once in the policy.
   Assertion added to `test_immutable_markdown_is_linted_without_rewrite_authority`.
7. A nested `.git` under an ignored path was exempted whatever it held, so a linked worktree of
   this repository placed there would be deleted with its branch left behind. A gitfile whose
   `gitdir:` resolves under this repository's common directory now refuses
   `retirement_nested_repository`; foreign gitfiles and directories stay exempt. Regression:
   `test_a_gitfile_below_an_ignored_path_naming_this_repository_refuses`.
8. The heading gaps were appended for any uncovered path, including `README.md`, and two tests
   pinned the contradiction. D-3 limits them to uncovered paths inside the selected Change;
   `inside_active_change`, beside `active_change_root` in `repository/openspec/identifiers.py`,
   applies that, and the two tests now agree with
   `test_template_conformance.py`.
9. False positive: `except OSError, ValueError, ...` is Python 3.14's PEP 758 form, legal without
   parentheses and without `as`; this repository declares `>=3.14,<3.15`, the module imports and
   the suites pass.

Also repaired here: `f34778bbb` had left one 108-character line in
`tests/unit/adapters/gates/test_source_format.py`, which the static gate's 100-column selection
would have refused; the string is split. `ruff`'s import-order finding on that file is an artifact
of running without the declared `force-single-line = true` import style; the gate's own
selection reports no error there.

## Second independent review, answered 2026-12-15 local

`ocr review --from 6903eb095 --to d644abb18 --analysis` completed (`review_status: complete`)
with five comments; each is answered in code, with a regression or an updated assertion.

1. The narrowed `official-openspec` row left `rebuild-record` matching nothing the generic
   `taplo` row does not already own. The row is removed, and the taplo row states the rule once:
   a Change-local `rebuild.toml` reaches it like every other TOML carrier.
2. `accepted_root_heads` returns the accepted root's pair whenever both heads are readable;
   equal heads are a current accepted root, not an unreadable one. When the coordinates really
   cannot be read, the bootstrap stops emitting the invoking lane's heads: it clears them and
   its `command` is the accepted root's status read, which is what `accepted_closeout_command`
   already falls back to.
3. `_other_owner_refusal` attaches an owner only when the assignment's `mutation_policy` is not
   one this gate formats. A vendored or generated path this gate would format keeps the bare
   refusal instead of naming `prettier` and the command that just refused it. Regression:
   `test_a_requested_path_the_review_excludes_keeps_the_bare_refusal`.
4. The `official-openspec` row's `format_check` was `nox -s format_check`, which runs this gate
   with no requested path and skips every `official-owner-only` item. It now names its own gate,
   `ethos prove --gate openspec --json`. Regression:
   `test_an_official_openspec_request_names_the_openspec_check`; the two assertions that pinned
   the old value are updated with the reason.
5. `_this_repository_gitfile` received a path relative to the walked root and read it from the
   process working directory, so it missed every gitfile when closeout ran from another root.
   It is now anchored at `root`. Regression:
   `test_a_foreign_gitfile_below_an_ignored_path_is_reviewed_content`, read from the accepted
   root, where a relative read would have refused a foreign gitfile it should accept.

## The two split modules

The second review's regressions pushed `tests/unit/adapters/gates/test_source_format.py` to 520
and `tests/unit/lanes/retirement/test_content.py` to 505 effective lines, past the 500 ceiling
that `ethos prove --gate openspec` enforces. Each splits by semantic ownership rather than by
size: `test_source_format_ownership.py` holds the cases answering _whose_ a refused path is, and
`test_content_gitlinks.py` holds the cases answering _which_ `.git` entry is reviewed content.
After the split the four modules measure 461, 61, 457 and 53; `lane format`'s `(exit, result)`
helper moved to `tests/support/ethos_cli_runner.py` as `lane_format`, so the two modules share
one implementation. The four modules pass 115 cases in 88.06s at `75503edb8`.
