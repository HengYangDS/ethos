# Design

## Context

See `proposal.md` — Why, and the five gaps of 0.2.0-beta.14 under What Changes. Read at the accepted
head `6903eb095` on 2026-12-14; the code coordinates below are from that head.

The five gaps share two shapes.

- **A verdict assembled per entry.** `ethos land --closeout` builds its continuation in
  `application/land/closeout.py` (`closeout_resolution`, `closeout_continuation`) from the
  invocation root, so from a lane root it names `--expect-head <lane head> --root <accepted root>`,
  which the accepted root refuses. `ethos lane retire landed`'s root form and branch form disagree
  for the same reason: `linked_admission.landed_gaps()` folds a lane's gaps only `if branch and
lanes`, so the root form reports no gap, and `linked._continuation` renders an apply without
  `--branch`, which the same admission refuses (`retire_branch_required`).
- **A judgment that does not read Git's view.** `lane_retirement/content.py::_snapshot` walks the
  worktree with `os.fwalk` and refuses any entry named `.git` below the root, without asking
  whether Git carries it. The review list beside it (`unreviewed_content()`) asks Git
  (`git ls-files --others`), so an ignored scratch repository is invisible to the review and fatal
  to the snapshot. The same name-only rule is the open defect
  `defects/empty-git-directory-refuses-lane-retirement.md`.

Gap 4 is a shift-left gap: `admission/current/resolution.py` and `openspec/lifecycle/scope.py`
emit `openspec_material_path_uncovered:<path>` and point at `ethos status --json`, while
`openspec/template_conformance.py` already names the exact missing headings that status reports.
Gap 2 is an ownership question, decided in D-4 below.

## Goals / Non-Goals

- Goals: each of the five results carries what the reader needs in one pass; every continuation is
  a command the next invocation accepts; one computation per verdict.
- Non-Goals: no new refusal code whose only content is another refusal's text where a gap already
  exists; no change to the review requirement for ignored residue (that is intended; see
  `defects/landed-lane-retirement-asks-review-for-nontracked-paths.md`); no Change Markdown left
  unchecked (D-4).

## Decisions

### D-1: one verdict, one continuation, computed in the owner

The closeout continuation is computed once, from the exact subject the refusal names, in
`application/land/continuation.py`, which owns every command a closeout reader runs next. When
`accepted_root_required` is present, the accepted root that the gap names supplies the coordinates:
the owner reads that root's own `integration_coordinates` and renders the preview
(`ethos land --closeout --expect-head <its accepted head> --candidate-head <its candidate head>
--root <accepted root> --json`). When those coordinates cannot be read, the continuation is
`ethos status --root <accepted root> --json`. A continuation never carries the lane's head as
`--expect-head`.

The retirement root form is a projection of the lane linked at that root. The root form resolves
the lane by its path (else by the branch the root has checked out), folds exactly that lane's
`required_gaps` as the branch form does, and its continuation carries `--branch <lane>`, because the
admission admits no apply without one. `retire_branch_required` remains only for an apply whose root
names no lane, which is the accepted root.

Alternatives considered: teaching each entry to re-run the other entry's computation (two
authorities, the defect again); deleting the root form (a real convenience for the common case of
standing in the lane).

### D-2: the worktree's content view is Git's

`_snapshot` keeps binding every entry it walks, so drift detection and receipt recovery are
unchanged, but `retirement_nested_repository` applies only to a `.git` that Git carries: tracked, or
untracked and not ignored. A `.git` beneath an ignored path is deleted with its directory as one
ignored unit and never enters history; the review list already does not show it. The snapshot reads
the ignored directories once (`git ls-files --others --ignored --exclude-standard --directory -z`)
and skips the refusal when the `.git`'s parent is covered by one.

This also closes `defects/empty-git-directory-refuses-lane-retirement.md`: an empty `.git`
directory in an ignored path no longer refuses. A `.git` in a tracked or untracked-non-ignored path
still refuses.

Alternative considered: skipping ignored paths from the walk entirely. Rejected: the receipt binds
the whole preimage for drift and recovery, and the review list must keep showing ignored residue
(`landed-lane-retirement-asks-review-for-nontracked-paths`).

### D-3: prewrite carries the headings status computes

`openspec/template_conformance.py` is the one owner of "a Change artifact lacks a template heading".
For each uncovered path inside an active Change, the prewrite scope report appends that Change's
`openspec_template_heading_missing:*` names beside `openspec_material_path_uncovered:*`, and keeps
the same next action status gives. No second heading computation is introduced.

Alternative considered: having prewrite call `ethos status` as a child. Rejected: a child process
for a list the same tree can compute, and two sources of the same names.

### D-4: active Change Markdown is Prettier's

Facts (read at `6903eb095`): `.config/checks/format-selection/policy.toml` gives
`openspec/changes/*/**` to `official-openspec` (`official-owner-only`, priority 100) and `.md` files
to `prettier` (`native-formatter`, priority 0). Precedence makes the official row win for every
Change file, so `ethos lane format --check` refuses an explicitly requested Change Markdown with
`source_format_other_owner` and `files=0`; the `openspec` gate checks template conformance, not
Markdown layout, so nothing checked the two Prettier failures the reporter found by hand.

Decision: an active Change's Markdown is ordinary authored Markdown. The official row narrows to
`openspec/config.yaml`, `openspec/specs/**` and the Change's machine metadata
(`openspec/changes/*/.openspec.yaml`); `openspec/changes/<active>/*.md` falls to the Markdown row
(prettier, `ethos lane format`, markdownlint-cli2 as validation owner). Archived Changes stay
immutable: `format_selection._assignment` forces `forbidden` under `openspec/changes/archive/`
whatever the row says.

Independently of the decision, every `source_format_other_owner` refusal names the owning
`format_owner` and the command that checks it, so a path that stays other-owned is never a dead end.

Alternatives considered: naming `ethos prove --gate openspec` in the refusal (that gate cannot
repair layout, so the failures would still ship); exempting Change Markdown (against the owner's
requirement that nothing is exempted from checking).

## Risks / Trade-offs

- A Change artifact outside Prettier's conventions would now be refused by `lane format --check`
  and fixed by its apply. Mitigation: the change lands with the proof's own format gate, which
  judges the same declared owner, and the archive stays immutable.
- The closeout continuation reads the accepted root's status in the blocked path, which costs one
  more status read there. Mitigation: it is the same read the accepted-root preview performs; when
  it fails the continuation falls back to `ethos status`.
- The ignored-path read adds one Git call per retirement snapshot. Mitigation: one call per
  snapshot, and the snapshot already makes several.

## Migration Plan

One lane, no runtime migration. Rollback: revert the policy row and the refusal text; both are
declarative.

## Open Questions

None that change the approach; the runtime reproductions decide the exact failing command forms.
