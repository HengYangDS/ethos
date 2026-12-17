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
- **The regression cases take the defect's real shape and the boundary shape alike.** Three cases
  share the four active Changes, the ambiguity gap naming them and two changed paths. A blocking
  official report that already carries the gap resolves to `block` with exactly that gap, no
  commitment, `openspec list --json` as the next action, the user decision required and a
  `not_available` scope report carrying the same gap; that case is enforced on every run. A
  passing official report with the four Changes in the official list and
  `attested_archive_transition` stubbed to the archived `keep-github-alone` Change reaches the
  archived branch, and an unmarked case asserts the stub is consulted, so the precondition is
  enforced apart from the defect's outcome. The same passing-report shape must resolve to
  `block` with exactly the ambiguity gap named, no commitment, the user decision required and a
  `not_available` scope report carrying the same gap and the resolution's verdict; that case is
  marked `xfail(strict=True, raises=AssertionError)`, because on the current head it gets
  `verdict="pass"` with commitment `change:keep-github-alone` beside a scope report of `block` /
  `archive_attested`. The repair Change makes it pass and removes the marker.
- **No spec delta.** No requirement or shipped behavior changes, and the Change sets `skip_specs`.

## Risks / Trade-offs

- The outcome case fails by design while the defect is open, and the suite counts it as skipped;
  `raises=AssertionError` keeps setup and product errors as failures. If the repair stops
  consulting `attested_archive_transition` for the passing-report shape, the unmarked precondition
  case fails with it, and the outcome assertions are revisited with the repair's own test.
