# Proposal

## Why

On a work lane whose tree holds several active Changes, the pre-commit hook attributes a commit
to an archived Change and reports the changed paths as uncovered, instead of refusing the
ambiguity among the live Changes. 影片项目 (`local_154db1bc`) reported it on 2026-12-16 16:29:11
and reproduced it at 17:11: the same tree and paths yield `openspec_active_change_ambiguous` from
`ethos status` and from a bare `ethos lane prewrite`, but `archive_attested` naming the archived
`keep-github-alone` from the hook. No entry under `defects/` says so, and no test combines an
ambiguous official surface with an archived transition.

## What Changes

- One entry is added under `defects/` in the YAML front matter form,
  `prewrite-archived-attribution-shadows-ambiguous-intent`. It carries the peer's report and raw
  fields, the mechanism read in the source on the lane head, the two layers of the defect
  (attribution, and the verdict disagreeing with its own material scope), and what is unproved.
- Four regression cases are added to `tests/unit/admission/current/test_resolution.py` around
  the ambiguity gap naming four active Changes. A blocking official report keeps that gap on
  every run with the archived transition stubbed; a passing official report with the four
  Changes listed resolves to the stubbed archived `commitment` and `scope.archive_authority`,
  asserted by an unmarked case; an unmarked companion case runs the resolution over the real
  fixture with `attested_archive_transition` stubbed, captures the governance report the
  resolution consumes and characterizes the open defect at both layers: that report is a pass
  with `change` `keep-github-alone`, the `post_archive_closeout` scope binding and the four
  peers listed, and it drives the resolution to consult the stub and return a pass; and that
  real governed repository, run through the real governance report and resolution with
  `attested_archive_transition` stubbed, must resolve to block with the ambiguity gap named, no
  commitment attributed and `user_decision_required` true, its scope report agreeing with its
  verdict. The last is `xfail(strict=True, raises=AssertionError)` while the defect is open;
  the repair Change makes it pass, removes the marker and replaces the companion
  characterization case.
- Its `since` is `v0.2.0-alpha.5`: the lines that open the archived branch, force its verdict and
  drop the selection gap came by `f3cbb8aff`, `8fddc8fe6`, `b77aa413f`, `c465a6a9b`, `818bbded0`,
  `33dfbcf33` and `238a44fe8`, and `git tag --contains` on each begins at that tag.
- One line is added to `CHANGELOG.md` under Unreleased, Changed.

Not breaking: no command, gate or shipped behavior changes; the suite counts the one expected
failure as skipped until the repair Change lands.

Out of scope: the repair. Whether the trigger order at `resolution.py:360-365`, the ambiguity
check at `:443` or the gap suppression in `governance.py:283-296` should change is a Change of its
own; the entry names the choice and leaves it open.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes, so the Change sets `skip_specs`.

## Impact

- `defects/`: one entry added.
- `tests/unit/admission/current/test_resolution.py`: the four regression cases added.
- `CHANGELOG.md`: one line under Unreleased, Changed.
