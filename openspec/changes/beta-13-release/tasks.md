# Tasks

## 1. Release entry

- [x] 1.1 Move the product version to 0.2.0-beta.13. Done when the lane's `ethos --version` reports
      0.2.0-beta.13 and the tests that read the version or the changelog pass. Evidence: lane
      commit `978b87aa8`; at `cbe89cecd` the lane's own source, `python -m ethos.cli --version`,
      reports `ethos 0.2.0-beta.13` (the `ethos` console re-executes in the runtime that the
      repository selects, built from `dev`); the test files that read `VERSION`, the changelog or
      `defects/` passed: `test_changelog.py`, `test_policy_attestation.py`, `test_pin.py`,
      `test_markdown_length.py` and `test_paradigm_conventions.py`, 188 tests (2026-12-03).
- [x] 1.2 Turn `[Unreleased]` into the `0.2.0-beta.13` entry, completed from the census of
      2026-12-03 (design decision 2). Done when `changelog_errors` reports nothing with
      0.2.0-beta.13 as its release target; the entry states each of the census's six missing or
      misplaced changes; each of its five uncertain findings is stated or left out with its reason
      recorded here; the line of the previous entry for a change made after its tag stands in this
      entry; and the entry states the law by state, the result of the copies run and where the known
      open defects are kept with their count at the lane head.
      The census's five uncertain findings: `fast-forward-prestate-identity` has no line of its
      own, since the entry states its closeout repair under Fixed and its task states belong to
      that Change (design, Non-Goals); the gate scratch makers are stated under Changed; the
      entries added to `defects/` are stated by count, and those closed in it by count and by
      name; the removal of `schema_retired` is stated under Changed; of the rehearsal's further
      refusals and options, the refusals are stated and `--download-prefix` and `--version-file`
      are left out, since they are inputs that ETHOS's own workflow passes to its asset assembly
      and no user sets. Evidence: at the lane head that closes this task, `changelog_errors` with
      0.2.0-beta.13 as its target returns nothing, and `test_changelog.py` with
      `test_markdown_length.py` passes, 69 tests (2026-12-03 13:46); the copies run is stated from
      the reader's report of 13:34 (lane commit `f17bcc4a1`, revised after the second review).
- [x] 1.3 Record what the release upgrades from. Done when `ethos lane upgrade-from --json` passes
      at the lane head against the committed `[release.upgrade_from]`, and the entry names the
      release with that command's counts of subjects and of unread records. Evidence: lane
      commit `10a75ffa7` records 0.2.0-beta.12 as `attested-main`. At `cbe89cecd` the command
      passed from the lane's source: the record equals the derived set, from 14 subjects (12
      pin the release and 2 select it alone) with 6 records unread, as the entry prints. The
      test of ETHOS's own binding passed with the record and failed with the previous one on the
      missing 0.2.0-beta.12; the binding was restored after that run.
- [x] 1.4 Fill the release's fields in the closed known-defect entries. Done when every entry whose
      state is `closed` holds a `fixed_in`, the four closed since the previous tag hold
      `fixed_in = "v0.2.0-beta.13"`, no entry holds an empty `since`, and a reading of every entry
      by the reading rules of the `known-defect-entries` design names none as malformed. Evidence:
      lane commit `7e953ad3c`. At `cbe89cecd` a script of the reading rules reads 88 entries, 76
      open and 12 closed, none malformed and none with an empty `since`; 8 closed entries hold
      `v0.2.0-beta.12` and 4 hold `v0.2.0-beta.13`, the tag this Change prepares.
- [x] 1.5 Read the second reader's nine findings against `dev` and the existing entries (design
      decision 3). Done when each that still stands is an entry under `defects/` with its `since`,
      each that does not is struck with the reading that showed it, and the repair of the gate
      scratch makers that landed with `ec3456aad` is stated in the entry. Evidence: lane commit
      `cbe89cecd`. Three readers read the nine against `dev` at `1018883ab` on 2026-12-03. Seven
      stand and are entries: the retirement of a landed lane that holds a nontracked path, the
      signature repair of a lane's own commit, the install smoke's leftover wheel, a caught
      refusal without a gap code, the staged refusal of a specification-tree repair, the
      900-second requirement and the `pythonpath` ruling. Two are struck. The interrupted test
      run recorded as passed came from the release lane's own tools: every command gate records
      its exit status and passes only on 0 (`adapters/gates/tool.py`, `contracts/verdict.py`).
      The refusal of `ethos lane project --apply` in a copy is the write admission's runtime
      binding (`adapters/repo/runtime/binding.py`), which a candidate that the copy does not
      select cannot meet; the copies run applies the preview's patch. The scratch makers' line
      is under Changed; their code is in `08e37ec28`, `594ea6e30` and `86f60f47b`. The review of
      2026-12-03 found the install smoke's entry overstated (it compares a leftover wheel's build
      identity with the head's and refuses it); the entry now states the refusal.

## 2. Acceptance

- [x] 2.1 Read the lane's diff against `dev` with an independent review. Done when the review covers
      every changed path of the lane and each of its comments has a verdict. Evidence: two fresh
      reviewers, `1018883ab..a240618eb` (six comments) and `a240618eb..f17bcc4a1` (ten comments),
      every changed path of the lane between them; each comment has its verdict in the triage
      files `beta-13/drafts/beta-13-release/review-2.1-triage.md` and `review-2.1-delta-triage.md`
      of the session's work directory, and the commit after `f17bcc4a1` applies the accepted ones.
- [x] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a path the lane changes. Done when none reports a finding on the committed head.
      Evidence: at `a205337ca` (tree `70ae6740`), the head that closes 1.2 and 2.1, the static
      checks passed before the queue, and the pre-check under host ticket `b13c2` (queued 13:53:20,
      admitted 13:53:21) ran 110 of 521 test files: 1,713 passed, 1 skipped, no finding (ended
      14:01:46). An earlier run at `e2990c8a0` passed with the same counts.
- [x] 2.3 Pass readiness at the lane head. Done when `ethos prove --readiness --execute` passes
      every gate that it runs on the committed head. Evidence: at `a205337ca` the tier's 27 gates
      passed one at a time as light work (13:51:05 to 13:53:04), and `ethos prove --readiness
      --execute` in the same ticket after the pre-check (14:01:47 to 14:02:42, released 14:02:42)
      passed 28 gates with 6 not run and no gap. The 28th is `code-static`, which runs only in the
      tier: alone, the product refuses its plan before any gate runs
      (`quality_obligation_unproven:behavior`, read 2026-11-30).

## Workflow follow-up

- The reader's pass is repeated on the release head. Each readable tree has a preview equal to its
  reading on the candidate, or a passed full proof, or is named with its reason, by the reader's
  record. No tag is created while a copy shows a new required gap or a new refusal, and the weekly
  page of the tag day states the result.
- The release head is qualified on both Forges before the signed tag. The build, the publication
  and the journey follow by the release guide.
- The release audit is read again before the tag; the tag step compares its unfixed findings with
  the release's recorded list.
