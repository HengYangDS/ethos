# Tasks

## 1. Release entry

- [x] 1.1 State the release in `VERSION` and `CHANGELOG.md`. Done when `VERSION` reads
      `0.2.0-beta.14`, `[Unreleased]` has become the `0.2.0-beta.14` entry from the census of
      2026-12-06 and this lane's own reading, and `changelog_errors` reports nothing with
      `0.2.0-beta.14` as its target. Read at `cef1bf6e7`:
      `changelog_errors(target="0.2.0-beta.14")` returns `()`.
- [x] 1.2 Mark both breaks. Done when the end of Python 3.12 and 3.13 stands under Removed and the
      tag derived from `VERSION` stands under Changed, each marked **BREAKING**, and the four shipped
      configuration facts are either stated or left out with the reason recorded here. The first
      three are stated under Changed: the two observer modules at `py39`, the four `TC001`-`TC003`
      ignores, and uv 0.13.12 in the supply image. The fourth, the GitLab image's digest, is left out:
      the entry states that the pipeline binds the rebuilt image by its digest and source commit, and
      the digest value itself is not a fact a reader acts on — it changes with every rebuilt image and
      is readable in the shipped `Dockerfile`.
- [x] 1.3 State what changed for each Change the census found missing. Done when
      `bounded-result-keeps-native-failure`, `release-resumes-pending-worktree-sync`,
      `release-unchanged-result`, `release-tag-from-version` and `published-release-history` each
      have their observable effect in the entry, `published-release-history`'s bullet carries the
      landed Change's four precisions, and the entry states the law by state, the copies run and the
      open defects with their count. At `b3bfd7b73` the entry states the open-defect count; the law
      by state and the test-ceiling line enter after the review of 2026-12-07. The copies run is
      stated at `3991d9973` from its own record
      (`build/runtime/work/beta-14/copies-20261207/README.md`): 14 trees, 5 pass, 9 block on gates
      of their own, and each blocking tree's gap list was read again under the runtime it already
      accepts at the same head — 8 identical there, and `di-effect` identical under 0.2.0-beta.13 —
      so no tree reports a gap that its accepted runtime does not already report. The entry prints
      the count for each gap code.
- [x] 1.4 Record what the release upgrades from. Done when `ethos lane upgrade-from --json`
      passes at the lane head against the committed `[release.upgrade_from]`, and the entry names the
      release with its counts. Passed at `3e2e7e4da`: 15 subjects, 3 on `0.2.0-beta.13`, 9 on
      `0.2.0-beta.12` and 2 selecting it alone.
- [x] 1.5 Declare the product's rehearsal peer. Done when `.ethos/release.toml` holds
      `[release.rehearsal]` with `peer = "github"`, the lane's status reports no `release-binding`
      gap, and the entry states the declaration. Committed at `93dddb835`; `ethos status` reports no
      gap there.
- [x] 1.6 Fill the release's fields in `defects/`. Done when
      `bounded-result-drops-native-failure`, `cancellation-test-socket-bound-too-tight`,
      `release-unchanged-reports-released` and
      `proposal-ref-refused-for-merged-release-history` each read `state = "closed"` with
      `fixed_in = "v0.2.0-beta.14"` and a sentence naming the repair as read at the head,
      `release-ref-moved-outside-ethos` stays open with the reading that shows no repair landed,
      every closed entry holds a `fixed_in`, no entry holds an empty `since`, and the
      `known-defect-entries` reading names none as malformed. The fields were filled at `fa1afe1ef`
      and the entries were then read again: the review of 2026-12-07 reopened
      `cancellation-test-socket-bound-too-tight`, since the bound change removes one cause and two
      of three loaded suite runs still failed after it, so it is not this release's repair. At
      `3991d9973`: 93 entries, 16 closed and 77 open, none malformed, none with an empty `since`,
      and four naming `v0.2.0-beta.14` — the three this lane closes and
      `beta13-release-notes-state-an-intermediate-supply-step`, which closed before this lane
      opened.
- [x] 1.7 Archive `supply-dompurify-3-5-1`. Done when its tasks 2.2 and 2.3 name their evidence
      (the full proof of 2026-12-04 recorded in owner-words T-36 and the hosted qualifications it
      names, since Attestation `bae08f60` is not in the current set), it stands under
      `openspec/changes/archive`, and `openspec validate` passes. Its tasks are ticked and committed
      at `126a59e78`; the archive commit follows the lane's last content commit and needs a full proof
      at its own head. Done at `3991d9973`: the Change sits at
      `openspec/changes/archive/2026-12-06-supply-dompurify-3-5-1` with its six tasks ticked, and the
      full proof at that head passed all 34 gates.

## 2. Acceptance

- [x] 2.1 Read the lane's diff against `dev` with an independent review. Done when the review
      covers every changed path of the lane and each of its comments has a verdict. Read on
      2026-12-07 by a reviewer that had not seen the lane, over `git diff dev...HEAD` at
      `3991d9973`: 13 findings, none blocking, each answered in `be8063541`. Two stood and are
      fixed there — task 1.6's evidence described the tree before the review reopened
      `cancellation-test-socket-bound-too-tight`, and tasks 2.2 and 2.3 named each other's
      recording commit. One does not hold: the entry's count of the modules that dropped the
      `__future__` annotations import is the number of the same files present at `v0.2.0-beta.13`
      and absent here, where 940 carried it and 4 do (two kept the import, two were added). The
      rest found nothing.
- [x] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a path the lane changes. Done when none reports a finding on the committed head. Passed
      at `983bf162a`: `format_check`, `markdown_lint` (325 files), `prose` (325 files),
      `repository_hygiene`, `config_quality` (79 files) and `secrets` all passed there and were
      re-run on the archive head. The ten test modules that read the changed paths pass with the
      declared pytest configuration, 309 tests in 53 s, under `-n 2` at nice 15; measured wall
      54.2 s, CPU 106.5 s (ratio 1.96), `ps` tree peak 198% with no two consecutive samples above
      200%. Recorded at `0847f727f`.
- [x] 2.3 Pass readiness at the lane head. Done when `ethos prove --readiness --execute` passes
      every gate that it runs on the committed head. Passed at `0847f727f` from the lane's own
      environment (`$L/.venv/bin/python -m ethos.cli`): `prove: observed`, and `lane status` reads
      `pass ready`. Two findings came first and neither is a defect of this lane: the runtime
      interpreter reported `gate_provider_source_mismatch` for nine gates because the shared runtime
      was built at `c391427d7` while `src/`, `tools/`, `pyproject.toml` and `uv.lock` are unchanged
      since that commit; and `repository-audit` read `.pytest_cache` at the root, a cache the
      repository does not declare (`cache_dir` is under `build/`) that an earlier test run of mine
      had written. Recorded at `d9574a69d`, and run again on the archive head with the same result.
- [x] 2.4 Write the step list of the release after this one, dated the day this Change was
      prepared, with each step that this release taught. Steps 15 and 16 added to
      `build/runtime/work/hardening/lane/due/beta-15-release.md` on 2026-12-07.

## Lifecycle preconditions

Not tasks. The lane opened only in this state, and the state still holds:

- The build-isolation repair (`build-isolation-requires`, D-79b) is landed and published, and the
  hosted CI on that `dev` (`c391427d7`) is green on both Forges.

## Workflow follow-up

- The reader's pass is repeated on the release head. No tag while a copy shows a new required gap
  or a new refusal.
- The release head is qualified on both Forges before the signed tag, and the tag decision goes
  to the owner the day before the tag.
- The probe of the release tag states the head's rehearsal; that reading closes task 5.3 of
  `rehearsal-admission`, which the lane after the tag archives.
- If a landing follows this lane before the tag, the entry is read against the diff from the
  release head to the tag's head (decision 1).
- The release audit is read again before the tag.
