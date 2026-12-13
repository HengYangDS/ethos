# Tasks

## 1. The declaration

- [x] 1.1 Add `pipeline-proof` to the paradigm's `reporting` list and the `proof` pattern under
      `[pipelines]`, with the model field that admits it. Done when the declaration cases pass and
      an unknown key under `[pipelines]` is still refused. Evidence:
      `test_paradigm_declaration_fails_closed[proof-*]` and `[pipelines-unknown-key]`.

## 2. The reader and the report

- [x] 2.1 Add the reader beside the pipeline-model reader: a GitHub `run` step or a GitLab job's
      `script` (with `extends`) counts when it runs the full proof; templates, `default`,
      `before_script` and `after_script` do not. Done when the reader's cases for each scenario of
      the spec delta pass. Evidence: `test_a_forge_holds_the_rule_with_a_job_of_the_full_proof`.
- [x] 2.2 Report one gap per Forge without a counting job, and one on `.config/ci/` with no pipeline
      file, each with its repair text. Done when a tree with a gap keeps verdict `pass`, no required
      gap and an empty next action. Evidence: the same cases and
      `test_the_repair_names_the_common_model`.

## 3. The common model and the fixtures

- [x] 3.1 Give the conforming fixture a GitHub workflow that runs the full proof, and adjust the
      cases built without one. Done when the exact gap lists of the paradigm tests are unchanged.
      Evidence: `tests/unit/repository/` and `test_status_paradigm.py`.
- [x] 3.2 Assert that the common verification model's rendered GitHub and GitLab files report no
      `pipeline-proof` gap. Done when the model's test passes and fails with the proof step removed.
      Evidence: the `unproved` case of the model's rendering test.

## 4. Documents

- [x] 4.1 Write the changelog entry. Done when the documentation gates pass. Evidence: Prettier
      and Vale on `CHANGELOG.md`.

## 5. The gates before the proof

- [x] 5.1 Run `ethos lane format --check` on the lane. Done when it reports no refusal and a second
      run reports the same. Both runs on 9c53286fe reported no refusal (2026-12-14 05:04:34 and
      05:04:42).
- [x] 5.2 Run the pre-check on the lane head. Done when it reports no finding. The pre-check pp-pc2
      on 9c53286fe reported no finding (ended 05:05:38).
- [x] 5.3 Run the readiness tier on the lane head. Done when every gate it can run without the full
      proof passes. The readiness tier pp-rd2 on 9c53286fe passed 28 gates with none failing
      (05:06:44 to 05:08:03).

## Workflow follow-up

- The lane was merged with dev after `release-age-readers` landed (`727845e74`, 2026-12-14); the
  changelog's `### Added` was the only conflict, and both sides stand.
- The patch's size, measured 2026-12-14 at 9c53286fe: +169 product and +309 test lines against dev
  `782343396`.
- One independent review of the whole change before the archive: the model review of
  `782343396..727845e74`, reader pp9 for the files it left unread, and the review of
  `727845e74..9c53286fe` (2026-12-14).
- When this ships, the five repositories that run no ETHOS proof, and ETHOS, report the gap; their
  sessions are told, and the owner is asked who moves symphron and web-ingestion-benchmark.
