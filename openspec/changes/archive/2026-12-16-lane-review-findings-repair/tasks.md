# Tasks: answering the lane's model-review findings

## 1. Close the refusal gaps

- [x] 1.1 `record_binding` refuses with `lease_generation_stale:<lane_ref>` when a mint that
      carries a binding names no stored `leases` row; a case drops that row, calls it, and
      asserts the refusal; `pytest tests/unit/lanes/lease/storage` passes.
- [x] 1.2 `reacquire_lease` maps a `minted_binding` failure to `lease_identity_unavailable:<branch>`
      with `identity_unreadable_diagnostic`; a `test_reacquisition.py` case stubs the reader to
      raise and asserts the gap, and the file passes.
- [x] 1.3 `CurrentAuthority` carries `all_gaps`, and `gaps` returns every one of them; a case in
      `test_public_projection.py` with a foreign holder and generation 0 asserts both gaps, and
      the file passes.
- [x] 1.4 `archive_preflight_report` requires `root` and `actor`; its two test calls pass them,
      `pytest tests/unit/cli/test_lane_lifecycle_public_projection.py` passes, and ruff reports no
      unused default.
- [x] 1.5 The retirement's identity step keeps the `isinstance` guard on `authority["lease"]`;
      `pytest tests/unit/lanes/retirement` passes.

## 2. Pin what the tests claim

- [x] 2.1 `test_effect_boundaries.py` asserts each injected key's presence matches its expected
      value, so a regression emitting the keys as `None` fails; the file passes.
- [x] 2.2 `test_abandonment_admission.py` drops the `expired` branches its parametrisation can no
      longer reach; the file passes and the expired paths stay covered by their own tests.
- [x] 2.3 `tests/support/lifecycle_cases.py` gains `expire_lease`, and
      `test_public_projection.py` calls it instead of writing both storage rows by hand; the file
      passes.
- [x] 2.4 `test_reacquisition.py` pins that a reacquire whose session id matches but whose control
      pid and start time differ is recognised; the file passes.

## 3. Verify the whole batch

- [x] 3.1 The lease test files pass together: `tests/unit/lanes/lease/storage/`,
      `test_takeover_binding_boundaries.py`, `test_rebind.py`, `test_reacquisition.py`.
- [x] 3.2 `pytest tests/architecture/test_parallel_implementations.py` passes.
- [x] 3.3 The repository's ruff check and format check pass on every touched file with
      `.config/checks/ruff/ruff.toml`, and the Markdown checks pass on the Change's own documents.

## 4. Answer the model review of this repair

- [x] 4.1 Every surface that reads a Lease reports the authority's full gap list: prewrite takes
      the lease check's `required_gaps`, start and merge use `holder_identity.identity_step`, and
      the archive effect records `lease_generation` for every state so admission itself refuses;
      `pytest tests/unit/admission/current/test_public_projection.py
tests/unit/lanes/lifecycle/archive/test_effect_boundaries.py
tests/unit/lanes/test_lane_start.py` passes.
- [x] 4.2 Retirement admits a Lease only when the store reports it `missing` and never converts a
      structured store refusal into `unknown`; `pytest tests/unit/lanes/retirement` passes.
- [x] 4.3 Holder identity reads the session marker only from the runtime's environment, through
      one `ps` reader; `pytest tests/unit/adapters/test_holder_identity.py` passes.
- [x] 4.4 Handoff, reacquire and takeover name identity gaps from `holder_identity`'s own checks
      and keep the first non-identity gap; their tests drive the observed lineage rather than
      replacing those checks, and `pytest tests/unit/lanes/handoff` plus
      `tests/unit/lanes/lease/test_reacquisition.py` pass file by file.
- [x] 4.5 The store keeps a generation's first binding, the command layer names `--authorize` only
      for rebind, and a takeover authorization that cannot be read keeps its cause; `pytest
tests/unit/cli/test_lease_commands.py tests/unit/cli/test_lane_lifecycle_public_projection.py
tests/unit/lanes/lease/test_rebind.py tests/unit/lanes/lease/storage` passes.
- [x] 4.6 The reviewed tests use the shared child environment in `tests/support/ethos_cli_runner.py`
      and restore the expired-Lease retirement rows; `pytest
tests/unit/lanes/test_lane_write_lease_holder.py
tests/unit/lanes/retirement/test_abandonment_admission.py` passes.
- [x] 4.7 The repository's ruff check passes on every touched file, and the new head's review
      record carries a triage with one verdict per finding. Done: static precheck passed at tree
      `f8a6e4e2` (2026-12-15); triage written to
      `proof/review-1f6aab233-5873141d5.triage.md` with verdicts for all 7 comments.

## 5. Answer the later review rounds

- [x] 5.1 The round-23 review's four findings are answered: the status-unreadable test, the
      takeover helper's default confirmed, the uncertain verdict kept, and the prose defect
      re-raised. `fd21762fa` and `90bc8b92a` carry the fixes, and
      `proof/review-5873141d5-fb43d4ff1.triage.md` states one verdict per comment.
- [x] 5.2 The round-24 review's traceback finding is fixed and pinned, and its weakened-check
      finding is confirmed as the intended repair of round-23's verdict finding;
      `proof/review-fb43d4ff1-fd21762fa.triage.md` carries both verdicts.
- [x] 5.3 The round-25 review ran on the second bound model (`dmxapi/gpt-6.3-astra`) and showed
      the traceback test did not discriminate the fix; `2aa659b5e` strengthens it and
      `proof/review-fd21762fa-90bc8b92a.triage.md` states the verdict.
- [x] 5.4 The files the round-23 review could not read are covered by an independent reader: a
      fresh read-only subagent read all five, reported eight findings, and each is answered in
      `4f528c147` or in this Change's text, one `- ` line per file under that record's triage.
- [x] 5.5 The round-26 review of `4f528c147` records one verdict per comment under
      `proof/review-d7a8a64ab-4f528c147.triage.md`; all eleven are answered in the worktree.
- [x] 5.6 The round-27 review of `d09fdb60c..13aa05864` states one verdict per comment under
      `proof/review-d09fdb60c-13aa05864.triage.md`; all twenty are answered, and the regression
      they exposed (two test stubs pinned to a moved reader, three functions over the
      decision-density allowance) is fixed, with 1706 tests passing across the six directories
      those fixes touch.
- [x] 5.7 The round-28 review of `1ac7de537..660d747bc` states one verdict per comment under
      `proof/review-1ac7de537-660d747bc.triage.md`; all seven are answered, and a writer that
      does not mint the state store reads an absent one as empty in memory, so a Lease writer
      still refuses with `work_lane_missing_lease` and leaves no file behind.
- [x] 5.8 This Change decides a Lease in state valid or expired by the same holder comparison,
      so the retirement test's `[expired]` boundary pins
      `foreign_work_lane_retire_authority_required` for another session's expired Lease; the
      nine-directory regression's one failure is answered and
      `tests/unit/cli/test_lane_retirement.py` passes (31).
- [x] 5.9 The round-29 review's four findings are answered: a Lease rename or rebind commits
      through `commit_or_uncertain`, and both commands report an unconfirmable commit as
      `unknown`; a start compensation carries each cleanup step's own verdict, so a step whose
      Git effect timed out reads `unknown` instead of the step's block code; and a handoff
      compensation treats a Lease row the removal already dropped as the goal state, while a
      different generation on the branch is still named left behind.
      `test_a_rebind_that_cannot_confirm_its_commit_is_unknown`,
      `test_a_retained_topic_rename_that_cannot_confirm_its_commit_reads_unknown`,
      `test_a_compensation_that_timed_out_reads_unknown_not_the_step_code`,
      `test_a_lease_already_gone_leaves_nothing_behind` and
      `test_a_different_lease_on_the_branch_is_still_named_left_behind` pin them.
- [x] 5.10 The round-30 review's findings are answered: a rebind whose commit cannot be
      confirmed reports `unknown` in both verdict and state, states no Lease and keeps the store
      error as its diagnostic; a retained-topic rename takes every error's verdict from
      `error_verdict`, so a refusal naming an unconfirmed write reads `unknown` whatever type
      carries it; and a hook refusal whose verdict is `unknown` says so in its state while its
      decision still blocks the commit. `test_a_rebind_that_cannot_confirm_its_commit_is_unknown`
      runs the real command through the store seam,
      `test_a_retained_topic_refusal_carrying_an_unconfirmed_write_reads_unknown` and
      `test_a_refusal_reaches_the_committer_with_every_gap_and_its_own_verdict` pin the other two,
      and the retirement boundaries pin a known refusal's verdict and retire the caller's own
      expired Lease through the full apply (`owned_expired`).
- [x] 5.11 The independent reading of the round-29 group the review's budget left unread is
      answered: a handoff compensation whose first Lease check raises a registered code as a
      non-`ValueError` (a store fault such as `state_schema_lease_trigger_present`) refuses with
      that code instead of escaping the import's handler, and the compensation states `unknown`
      for an unconfirmed revoke itself rather than leaning on its caller's reduction.
      `test_a_registered_runtime_error_before_the_removal_stays_a_refusal` and
      `test_an_unconfirmed_revoke_is_an_unknown_refusal_of_its_own` pin them.
- [x] 5.12 The full precheck's findings on the reviewed head are answered: the test doubles that
      the later rounds repeated (an unconfirmed commit, a failing commit, a schema that needs a
      migration, a timed-out Git effect, a refused import ref update) each have one owner in the
      test support modules; the command reference lists `ethos lane lease rebind`; and the rename's
      refusal of an unreadable binding and the staged-size index reads are tested directly.
      `test_no_behavior_is_implemented_twice`, `test_command_reference_is_the_rendering_of_the_command_tree`,
      `test_a_rename_refuses_to_move_an_unreadable_binding` and
      `test_a_batch_reply_frames_only_the_blobs_it_carries_whole` pin them.

## 6. Answer the repository-wide audit

- [x] 6.1 One `state_transaction` in `src/ethos/adapters/store/state/schema.py` opens every
      state-database write transaction under the declared `timeout.lock_seconds` wait, and the
      call sites that wrote the three-line preamble themselves now use it;
      `test_state_transaction_waits_the_declared_lock_and_keeps_its_blocks_outcome` pins the wait
      and both outcomes.
- [x] 6.2 A handoff import's compensation removes its Git carriers outside the write lock and
      takes the lock only for its Lease read and revoke;
      `test_a_failed_import_removes_its_carriers_between_two_short_lease_transactions` pins the
      order.
- [x] 6.3 A lane start whose Lease or hook-runtime write meets an unavailable store reports
      `lane_start_state_unavailable` with the store's condition as its diagnostic, instead of
      reaching the command boundary as a traceback;
      `test_a_store_refusal_of_the_lease_write_names_lane_start_state_unavailable` pins it.
- [x] 6.4 The hook protocol turns a store or process failure into a coded refusal;
      `test_a_store_or_process_failure_blocks_the_hook_with_its_own_message` pins both.
- [x] 6.5 The pre-commit size and text checks read every staged blob through one
      `git cat-file --batch` process instead of one `git show` per staged file;
      `test_the_size_check_reads_every_staged_blob_in_one_git_process` pins the batch.

## Workflow follow-up

- Write the review record's triage, with one verdict per comment.
- Archive this Change, run the incremental precheck, prove the archived head, and land the lane.
