# Design

## Context

See [proposal.md](proposal.md) - Why. The paradigm already declares `role_homes`, `role_home` and
`attached_roles`, and its loader already refuses a table that leaves a declared role unplaced
(`paradigm_role_place_invalid`). The one reader of every governed page's front matter under a
documentation root is `document_gaps` in `src/ethos/repository/paradigm/documents.py`; the
repository-paradigm report runs it for `ethos status`, `ethos prove`, `ethos audit` and prewrite
admission alike. The paradigm's `reporting` list decides which obligations are named without
blocking. DR-0027 fixes the order: a new structure rule reports first and refuses one release
after the report.

## Goals / Non-Goals

- Goal: every governed page whose declared role has a home is compared with that home, and a page
  elsewhere is reported with its role and the expected home, from the one engine that already
  reads those pages.
- Goal: the first release reports and does not refuse, following the paradigm's existing
  `reporting` mechanism rather than a new switch.
- Non-goal: a check of first-level directories themselves. DR-0027 rejected a closed vocabulary
  of planes, and one wrong directory would then report twice: once as a directory and once for
  each page it holds.
- Non-goal: moving files. The repair is named, not applied, as for the decision-record rename: a
  move deletes one path and creates another, outside a carrier-text edit.
- Non-goal: judging a language variant's placement below the first level; that stays as the docs
  registry leaves it.

## Decisions

### The obligation lives in the existing document engine

`document_gaps` gains a `document-role-home` obligation and iterates the pages it already reads;
no new walk, no second list of pages, and every consumer of the paradigm report sees the gap at
once. A separate check module was rejected: it would repeat the tracked-page walk, the front
matter read and the docs-root resolution that this engine owns, and one fact would have two
owners.

### The comparison is page to home, with three exemptions

The check reads the page's declared `role` from its front matter and looks it up in
`documents.role_home`. A role outside the table (an attached role, or a role a repository's
taxonomy adds) is not compared: an attached page belongs with the pages it serves, and a taxonomy
role has no declared home to compare with, so the check states none and invents none. A page whose
path the declaration names keeps it: the `required` documents, the design owner, each reader page
and each projection are read by a tool or required by a path, which is the exception DR-0044
states. The exemption set is derived from the declaration at read time, never listed again.

### Report first, refuse later

`document-role-home` enters the paradigm's `reporting` list. Its gaps are named under the reported
gaps with their repair, and `ethos prove` passes while they remain; a release after the one that
reported it removes the obligation from that list and the same gaps become required. This is the
mechanism every obligation shipped after beta.10 uses, and it satisfies DR-0027's order without a
second switch per rule.

### The repair names the page, its role and the home, and is not applied

The gap carries a repair such as `move docs/reference/setup.md under docs/guides/, or correct its
role: role how-to has the home guides`. No handler is registered: moving a page is not an edit to
one carrier's text, and the repair platform is deliberately limited to those, as the
decision-record rename already is.

### A page directly in the documentation root

A page directly in the documentation root with an attached role stays there, as DR-0027 admits. A
page there whose role has a home is reported like any other page outside its home; DR-0027's
admission of a home-root file is the index.

## Risks / Trade-offs

- Every adopter sees a burst of reported gaps on upgrade, including repositories mid-move →
  accepted: the gaps do not change any verdict, each names its repair, and the reporting stage is
  exactly the period in which repositories move their own pages.
- A repository whose taxonomy adds a role expects a home from the check → the check states that no
  home is declared, and the fleet adds the row to the paradigm when it adopts the role; until then
  the pages are not compared, which is the narrower rule.
- A page named by path stays outside its home and passes → accepted: a path a reader fixes is the
  exception DR-0044 decided, and such a page is stated in the declaration, not hidden.

## Migration Plan

- ETHOS's own documentation tree already conforms; the check reports nothing there when it lands.
- Adopters move their pages in their own lanes; this Change moves none. Should the rule need to be
  unarmed, the obligation leaves the `reporting` list again and the gaps become required; no data
  or schema change is involved.

## Open Questions

None.
