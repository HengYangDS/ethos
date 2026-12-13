# Tasks

## 1. ETHOS's own release

- [x] 1.1 Admit a default of 0 for a floor row only, and declare the floor
      `supply.ethos_release_age_seconds` (default 0, seconds, bound 604,800). Done when the
      declaration cases pass and a row that is not a floor is refused with a default of 0.
- [x] 1.2 Show the value in `ethos lane repair-paradigm`, and report a value above 0 as a reporting
      obligation that holds no release. Done when a case shows the default 0 and a case with a
      declared wait keeps verdict `pass`, no required gap and an empty next action.

## 2. The obligation and the report

- [x] 2.1 Add the paradigm's default and the `release-age` reporting obligation, comparing each
      resolver in use where it reads its settings. Done when the release-age module's cases pass and
      a tree with a gap keeps verdict `pass`, no required gap and an empty next action.
- [x] 2.2 Show each resolver's native exemption entries in the paradigm report. Done when the
      report-level case shows a uv entry and an unread Mise file shows none.

## 3. The repair on request

- [x] 3.1 Add `--fill <obligation>` to `ethos lane repair-paradigm` with the release age's fill.
      Done when the command cases show the fill planned only when named, the next action carrying
      the request, and an unknown name blocked in preview and apply.
- [x] 3.2 Restate the request field wherever the catalog's tables and the next-action golden file
      restate the command. Done when the catalog and command-reference tests pass.

## 4. Documents

- [x] 4.1 Write the guide's paragraph on where an exemption belongs and the limits the design names,
      and the changelog entry. Done when the documentation gates pass. The guide's section on the
      release age in docs/reference/configuration.md and the changelog's Added entries are written;
      Vale, Prettier and the readiness tier's documentation gates passed on ab0a25ff7 (2026-12-13
      22:2x).

## 5. The gates before the proof

- [x] 5.1 Run `ethos lane format --check` on the lane. Done when it reports no refusal and a second
      run reports the same.
- [x] 5.2 Run the pre-check on the lane head. Done when it reports no finding. The pre-check rar-pc1
      on ab0a25ff7 reported no finding (2026-12-13 22:52).
- [x] 5.3 Run the readiness tier on the lane head. Done when every gate it can run without the full
      proof passes. The readiness tier rar-rd1 on ab0a25ff7 passed 28 gates with none failing
      (2026-12-13 22:2x).

## Workflow follow-up

- The prototype is
  `build/runtime/work/beta-13/drafts/release-age-readers/release-age-draft5-on-3c6260017.patch` on
  `dev` 3c6260017 (local, untracked); four of its fifteen files need a three-way apply on today's
  `dev`.
- The patch's size is measured before the cut of 2026-12-17; the tests have 775 lines of room.
- One independent review of the whole change before the archive.
- When this ships, the governed repositories are told that a lane moving the ETHOS version no
  longer waits a day after the release.
