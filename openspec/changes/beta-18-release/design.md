# Design: release head of 0.2.0-beta.18

## Context

See proposal.md, Why. The census is `build/runtime/work/beta-18/census-unreleased-20261221.md`
(local evidence of this session `local_d3b477c3`), read by seven read-only agents of one workflow
with Git alone, against every Change archived since `v0.2.0-beta.17` (`842cbd37b`, peeling to
`695fb13d8`, 2026-12-20 14:37:26 +0800) and against the shipped policy and configuration files.

`v0.2.0-beta.17`..`2dca279f2` (2026-12-21 05:52:47 +0800) is 39 commits (37 non-merge), with four
Changes archived since the tag: `gate-key-listing`, `git-signal-outcome`, `screen-surface` and
`screen-surface-ethos`. The lane cuts from accepted dev `2dca279f2`, where `dev`, `main` and
`candidate/dev` agree; the census is taken at that head and repeated if dev moves before the tag
(step 52 of the beta-18 due file). No `[Unreleased]` line describes behaviour no commit implements;
one set of observable changes is missing (row M1), and the three lines under `[Unreleased]` are
flagged F1-F3. `defects/` is unchanged in the range, with 104 entries, every one open.

The entry is dated 2026-12-21, the day the tag is made. D-192 started the Change early without
moving DR-0048's day of 2026-12-26; the owner then moved the day for this release: after this
session told the 重新思考工作 session that the tag day stayed 2026-12-26, he asked on 2026-12-21
10:10:43 「为什么保持原日期？越快越好啊」, so the tag is made as soon as the acceptance chain
completes. The owner-words ledger refused the entry (its body was changed outside the product;
`record status` reported the mismatch), so this design, DR-0050 and the due file carry his words
until the ledger accepts items again.

## Goals / Non-Goals

**Goals:**

- An entry that states every change an installer, a session or a required check can see, each line
  true at the release head.
- `VERSION`, `[release.upgrade_from]` and `defects/` consistent with the entry.

**Non-Goals:**

- Editing a published release page on either Forge, or any change to gates or specifications.
- Repairing product code, including the compact JSON print that F1 names. Code changes only where
  the review or the copies run finds that the release could not publish or would add a gap.

## Decisions

1. **The release states accepted dev at the landing head, not one Change.** D-190 gives this
   session the preparation of the frozen beta as beta.16's and beta.17's form did, not a release
   that hides the other Changes dev carries since beta.17. The census covers the whole diff, and
   every observable change it finds gets its line.
2. **Lines already under `[Unreleased]` are written text to check, not missing rows.** They were
   written by the lanes that ship them; the census reads them as written and flags any that is
   untrue at the release head.
3. **A changeset that is not in any tag states its own release date.** The entry carries
   2026-12-21, the day the tag is made. It first carried 2026-12-26, DR-0048's frozen day; the
   owner moved the day for this release on 2026-12-21 10:10:43 (「为什么保持原日期？越快越好啊」),
   after this session told the 重新思考工作 session that the tag day stayed 2026-12-26. The tag is
   made as soon as the acceptance chain completes, and the entry names the tag's day. If the tag
   falls on another day, the follow-up moves the date to that day and records why here. DR-0050
   records the move and its boundary: 0.2.0-beta.18 alone, DR-0048's freeze unchanged.
4. **Defects that this release repairs are deleted, not closed.** The rule landed in beta.15
   (`resolved-defects-leave`): the release that ships a repair deletes the entry and names it. The
   census's row for `defects/` reads the state field of every entry rather than its filename. No
   entry names a repair the four Changes in this range ship; the six entries that name a repair
   elsewhere keep it. 104 entries remain, and the entry names none.
5. **The independent census is a reader that has not written the entry.** Its result is kept under
   `build/runtime/work/beta-18/`. A row it reports as missing gets a line; a line it flags is
   corrected or removed with the reason here:
   - M1, the `screen-surface` Change, gets an `### Added` bullet naming the two reporting
     obligations, the `[screen]` profile section, the contract section with its required anchor,
     the language forms and the skill guidance.
   - F1: the line under `### Changed` overstated the indentation as covering every declared module.
     It is rewritten to name the 12 print sites that are indented — five in three `tools/ci`
     scripts and seven in six Node helpers (four under `src/ethos/adapters/gates/`, plus
     `src/ethos/adapters/openspec/configuration.mjs` and `relocation.mjs`) — and to say that
     `tools/ci/hosted_verification.py`, one of the declared modules, still prints its report
     compact. The paradigm scan misses that site because
     its `compact_json` form reads only `json.dumps(` inside the write call, and the report reads
     0 screen gaps at the release head. This release does not repair it (Non-Goals). The new
     feature the line omitted is M1's bullet.
   - F2: rewritten to state the contract the key covers (the mode and name of every committed
     path, a symbolic link with its blob) and that a result recorded under the old key is not
     compared with the new one, so the first comparison of each stated gate after the upgrade reads
     `none`.
   - F3: rewritten to state its real scope: the check does not fire on Windows, where a return code
     is unsigned; `git_attributes._marks` still reads any Git error as no marks; seven admission
     handlers let the error through; `remote_availability` and `remote_availability_not_probed`
     move to the new module `ethos.adapters.repo.git_remote`; a signalled `ls-remote` probe and
     the two top-level reads raise `git_process_signaled` instead of returning a value.
6. **The release keeps the beta.15 copies-run rule.** DR-0029's copies run is read by a session
   other than this one before the tag, and its gaps are compared with what the accepted runtime
   reports on the same heads. The host reads 18 governed trees; the first run proved 16 others at
   `dcd5e9539`, and the second-round run at the archive head adds `openai-responses-proxy-rust`
   (governed on 2026-12-20). The first run found one new required gap, di-effect's
   `source_generated_bytes_mismatch:.github/workflows/ci.yml` and the nine gate gaps derived
   from it; the owner waived it for this release alone (DR-0051), and the other blocking trees
   report the same gaps under their accepted runtimes.
7. **The tag word is D-190, D-192 and the owner's 10:10:43 words.** The owner's 2026-12-21 07:22
   choice gave this session the release's preparation (D-190), his 08:10:17 words started it now
   (D-192), and his 10:10:43 words (「为什么保持原日期？越快越好啊」) moved the tag day from
   DR-0048's 2026-12-26 to the day the chain is accepted, 2026-12-21 for this release only.
   DR-0048's freeze rule and DR-0040's gate stay: the two gate rows the owner left with the
   product build line (D-191: `store-retention` 17 of 18 and `proof-output-scratch` 14 of 18) are
   exempt per DR-0040 if they do not land by the tag. This release changes no gate row. The GitHub
   release protected-environment approval stays the owner's own click (D-2). DR-0050 carries the
   day the owner moved and its scope: 0.2.0-beta.18 only.

## Review findings (2026-12-21)

The independent review by agent `a185a218ed6737aa3`, which had not seen the lane, read
`git diff 2dca279f2 bb0a8cf1f` and the fix commit; its verdict was pass with notes, no must-fix.
Each finding and its answer:

1. **should-fix, new**: DR-0048 said the freeze stayed at 2026-12-26 and wrote no date, while this
   design moves the tag day. Answered by DR-0050, which records the owner's 10:10:43 words, moves
   the tag day of 0.2.0-beta.18 alone, and adds `updated_by: DR-0050` and its mark to DR-0048; the
   README rows name the relation.
2. **note, new**: the entry's date 2026-12-21 is the intended tag day and the tag does not exist
   yet. Accepted: the tag is made today once the chain completes, and decision 3 moves the entry's
   date if the tag falls on another day.
3. **should-fix, carried**: the Added bullet omitted the `screen-output` gap for a declared screen
   module entry (section `[screen]`, key `modules`) that names no tracked path. Added, as
   `repository_paradigm_screen_output:.ethos/profile.toml`, naming the entry to remove or the
   module that writes the screen.
4. **should-fix, carried**: the Added bullet omitted that the `jsx`, `typescript` and `tsx` rows
   gain the `tests` file patterns `javascript` already had. Added, with the five patterns named.
5. **note, carried**: "12 print sites in three `tools/ci` scripts and six Node gate helpers" was
   ambiguous and called two helpers gate helpers. Reworded here and in the entry: five in three
   `tools/ci` scripts and seven in six Node helpers (four under `src/ethos/adapters/gates/`, plus
   `src/ethos/adapters/openspec/configuration.mjs` and `relocation.mjs`).
6. **note, carried**: "instead of reading it as a refused patch" overgeneralised, since
   `staged_tree_scope`, `paths.check_write_paths` and `_resolve_without_workspace_intent` propagate
   in scope and gap paths. Reworded to "a refused patch or a scope reading".
7. **note, carried**: "two documentation obligations" was the wrong name; `SKILL.md` and
   `paradigm.toml` call them reporting obligations. Reworded to "two reporting obligations".

## Risks / Trade-offs

An entry written from the census can still miss a change that has no archival trace: a policy file
edited and reverted, or a behaviour reached only through an environment variable. The census reads
the tag against `dev` with Git, so a change that never touched a tracked file stays invisible to
it; the proof's own gates cover behaviour, not the entry's completeness. The entry states a
residual compact JSON print at `tools/ci/hosted_verification.py` that a reader may expect repaired;
it stays by Non-Goals, and the line says so. The Change is prepared on the day of the tag and
carries every change dev holds now; if dev moves before the tag, the census is taken again.
