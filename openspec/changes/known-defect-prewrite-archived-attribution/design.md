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
- **The regression test pins the outcome, not the trigger.** It stubs `attested_archive_transition`
  to return an archived Change and the official report to carry the ambiguity gap, then asserts
  the resolution is `block` with the gap, the user decision required, `openspec list --json` as the
  next action, and the scope report reporting the same verdict and gap. On the current head the
  archived branch opens only when the official report passes, so a report that names the ambiguity
  is not replaced; the test guards the combination if the trigger order changes.
- **No spec delta.** No requirement or shipped behavior changes, and the Change sets `skip_specs`.

## Risks / Trade-offs

- The test does not reproduce the shadowing itself: that needs the official report to pass as it
  does through the staged-tree hook path. The entry records the mechanism and leaves the repair
  and its own reproducing test to the Change that takes it.
