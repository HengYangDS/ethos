# Design

## Context

See proposal.md - Why. The defect sits at the boundary between the official OpenSpec report
(`src/ethos/adapters/openspec/governance.py`) and the current resolution
(`src/ethos/adapters/admission/current/resolution.py`): an archive closeout at HEAD lets the
official report pass without the selection gap, and the archived branch then attributes the
changes to the archived Change and returns `verdict="pass"` beside a material scope that says
`block`. Nothing reads `defects/`; the entry exists for the person who meets the refusal and for
whichever Change carries the repair.

The regression test sits at the resolution boundary, where the two tested behaviors meet: the
ambiguity tests in `tests/unit/admission/current/test_resolution.py` never provide an archived
transition, and the archive-attested tests in
`tests/unit/admission/test_prewrite_public_authority.py` stub the resolution itself.

## Goals / Non-Goals

**Goals:** one entry in the YAML front matter form that carries the peer's report, its raw fields,
the mechanism read in the source on head `4f99bfbfb`, the two layers of the defect and what is
unproved; a changelog line; one regression test in which an official report naming the ambiguity
of several active Changes meets an archived transition at HEAD, resolving to block with the
ambiguity gap named and a scope report that agrees with the verdict.

**Non-Goals:** the repair (the trigger order, the ambiguity check or the gap suppression named in
the entry), and any gate, test or shipped file reading `defects/`.

## Decisions

- **`since` is `v0.2.0-alpha.5`**, the first tag containing the commits that wrote the archived
  branch and the gap suppression (`f3cbb8aff`, `8fddc8fe6`, `b77aa413f`, `c465a6a9b`, `818bbded0`,
  `33dfbcf33`, `238a44fe8`), as the existing entries state the field.
- **The entry reports the peer's run as theirs.** Neither filmkit reproduction was repeated here;
  what this session read is the source on head `4f99bfbfb`, including the gap suppression in
  `governance.py:283-296`, which the report did not name.
- **The regression cases take the defect's real shape and the boundary shape alike.** Four
  cases share the four active Changes, the ambiguity gap naming them and two changed paths.
  `test_ambiguity_gap_blocks_and_names_the_ambiguity` feeds a blocking official report that
  already carries the gap with `attested_archive_transition` stubbed, so a later widening of the
  `archived` trigger cannot replace the gap silently: it resolves to `block` with exactly that
  gap, no commitment, `openspec list --json` as the next action, the user decision required and
  a `not_available` scope report carrying the same gap, and the stub is never consulted.
  `test_passing_report_with_listed_ambiguity_consults_the_archived_transition` feeds the
  passing-report shape and asserts the resolution itself: `commitment` and
  `scope.archive_authority` equal the stubbed pair, so the archived branch at `:472-476` and
  `:499-515` is pinned apart from the defect's outcome and the case stays unmarked.
  `test_archived_closeout_repository_characterizes_the_open_defect` runs the resolution over
  the same real fixture with `attested_archive_transition` stubbed and wraps the
  `openspec_governance_report` name the resolution calls, forwarding to the governance owner's
  function, so it checks the exact report the resolution consumes and the arguments cannot
  drift. It asserts both layers of the open defect: the report is `pass` with `change`
  `keep-github-alone`, the lifecycle scope binding `post_archive_closeout` and exactly the four
  peers listed, and that report drives the resolution to consult the stub and return `pass`
  with the stubbed commitment and archive authority, no gaps and no user decision. It is a
  characterization, not an invariant: the repair Change replaces it along with the marker. It
  stays unmarked so a resolution that stops reaching the archived branch for another reason
  fails there instead of leaving the marked case to fail for the wrong reason.
  `test_ambiguous_official_surface_is_not_replaced_by_an_archived_transition` is the end-to-end
  case: it builds a real governed repository whose HEAD commit archives `keep-github-alone`
  beside the four active Changes, lets the real governance report run over it, stubs
  `attested_archive_transition`, and calls `resolve_current_resolution`. It must resolve to
  `block` with exactly the ambiguity gap named, no commitment, `openspec list --json` as the
  next action, `user_decision_required` true, and a `not_available` scope report carrying the
  same gap and the resolution's verdict. Because the fixture is the real report, a repair that
  changes the governance seam (`governance.py:283-296` keeps the selection gap) flips it as well
  as a repair in `resolution.py`, which is why it is `xfail(strict=True, raises=AssertionError)`:
  on the current head it gets `verdict="pass"` with commitment `change:keep-github-alone` beside
  a scope report of `block` / `archive_attested`. The repair Change makes it pass, removes the
  marker and replaces the characterization case. The `user_decision_required` assertion matches
  the honest answer recorded in
  `defects/prewrite-archived-attribution-shadows-ambiguous-intent.md:50`; a repair that names
  the ambiguity without flagging a user decision does not satisfy the case.
- **No spec delta.** No requirement or shipped behavior changes, and the Change sets `skip_specs`.

## Risks / Trade-offs

- The outcome case fails by design while the defect is open, and the suite counts it as skipped;
  `raises=AssertionError` keeps setup and product errors as failures. The end-to-end fixture
  spends about 1.5 s on the real governance report; the case stays in the unit file because it
  is the only place the resolution and the archived transition meet. The characterization case
  pins the defect's current output, so a repair that changes `attested_archive_transition`'s
  signature or the archived trigger fails it too and replaces it with the marked case; a
  governance report that stops passing fails it before the marked case can fail for another
  reason. The fixture's tasks text is derived from
  the builder's file (`- [ ]` replaced by `- [x]`), so a wording change in
  `_write_active_change_carrier` does not desynchronise the archive.
