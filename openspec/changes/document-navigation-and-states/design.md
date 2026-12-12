# Design

## Context

See [proposal.md](proposal.md) for why. The facts this design rests on, read on `dev` `e943e6d39`:

| Fact | Where |
| --- | --- |
| `repository_context` slices eleven heading titles out of five documents into nine roles and emits each role's `sections` | `src/ethos/repository/context.py:22-90` |
| The packaged Skill tells agents to open "selected sections" | `src/ethos/resources/skills/ethos-repository-work/SKILL.md:37-49` |
| The declared states are six values; ETHOS's tree holds 62 `canonical`, 37 `active`, 1 `superseded` | `paradigm.toml [documents]`; the tree |
| `canonical_for` is read only by presence: the design owner must carry it, each projection must not | `src/ethos/repository/design/integrity.py:88-134` |
| `requires_reader_guidance` and the retained-consumer check admit `canonical` and `active` | `health.py:402-407`, `registry.py:355-363` |
| `plan_index_gaps` refuses a plan page its directory index omits | `health.py:88, 239-262` |
| A paradigm obligation named in `reporting` reports its gap without blocking | `declaration.py:482`, `paradigm.toml:16-25`, `report.py:129` |
| The repair command derives edits from reported gaps through one handler per obligation | `paradigm/repair.py:64-126, 606-623` |

## Goals / Non-Goals

- **Goals**: one declared owner for what each reader role reads; one lifecycle vocabulary for a
  page's state; one claim of subject ownership, the contract's links; ETHOS's own tree migrated
  through the mechanism adopters receive.
- **Non-Goals**: writing the vocabulary into the Product Design Contract (C10 of the docs plan);
  moving any page (C7); the fleet wave (C9); a new gate, template or generated artifact.

## Decisions

**D1. Reader roles become declared rows, and each role reads a whole page.**
`[documents]` gains `[[documents.reader]]` rows of `role` and `path`. The nine role names stay as
the external contract; `writing` is added for `docs/governance/writing-standard.md`.
`repository_context` emits one row per declaration row: `origin`, `role`, `source`, `path`,
`sha256`, `nonblank_lines`. `sections` leaves the payload and its consumers.
*Alternatives*: keep title slices with anchor validation — still a machine binding on a heading
title a retitle breaks, and the docs plan's §4 (the machine interface) rejects it; emit every page
under the docs root with its role — presents abandoned plans and history to agents as current
guidance.

**D2. The state vocabulary is the lifecycle; the old words depart by report.**
`states = ["canonical", "archived"]` and one `[[documents.departing]]` row per leaving value, each
naming the lifecycle state its page takes on: `active`, `planned` and `experimental` become
`canonical`, and `superseded` becomes `archived`. `departing_states` reads those rows, and
`allowed_states` unions them with the lifecycle and still subtracts the reserved values. The
declaration refuses a row that repeats a state, names a declared or reserved one, or becomes a value
that is not a declared state. Two obligations, `document-state-departed` and
`document-relation-departed`, are added to `reporting`, so each page that still uses a departing
value or the retired key is named with its repair while no verdict changes. One fact, the row,
drives the accepted vocabulary, the gap's repair text and the handler's edit.
*Alternative*: write `canonical` for every departing value in the handler — a page recording
history would take the state of current truth, which is wrong about the page and would need a
second rule to correct.
*Alternatives*: flip the vocabulary now — it would refuse every adopter holding an `active` page
inside the freeze, which DR-0035 forbids for a rule that can enter in the reporting state; keep six
states and only migrate ETHOS — leaves the law saying two things.

**D3. `canonical_for` retires and the contract's links own normativity.**
The key leaves the 34 pages; design integrity requires `state: canonical` on the design owner and on
each projection and no longer inspects the key (the owner check drops it; the projection check stops
refusing it, because the departing obligation now names any survivor). The `relations.projects`
relation stays: it declares a projection, not a subject owner. `normative_sources` stays as the
profile's reachability binding, unchanged.
*Alternatives*: keep the key as documentation — two claims of one fact, and the one no gate reads;
make `normative_sources` the owner — it names paths, not subjects, and the registry's own contract
says the contract's links decide.

**D4. Plan discoverability is a generated view.**
`plan_index_gaps` and the portability sentence naming it are removed; a plan is found by its
declared `role` and `state`, which the registry already reads. *Alternative*: keep the index gate and
generate the index file — a second artifact beside the front matter, which the docs plan excludes.

**D5. The repair command carries the migration.**
`document_gaps` yields the two gaps from a page's front matter, read through the registry's one
front-matter parser, and `paradigm/page_repair.py` holds the handlers that rewrite the `state:`
line, the visible `Status:` paragraph, and the `relations` block (`relations: {}` when the retired
key was its only relation). The handlers move out of `repair.py` because that file passes the
500-line ceiling with them; `Repair` and `Handler` move to `gap.py`, which already owns the gap
record. ETHOS runs the preview, reads every edit, then applies it in the same lane. *Alternatives*:
a one-off edit of 71 files — the mechanism would not exist for adopters and the law would be
ETHOS-only; a new command — the repair command already owns declared-carrier correction and would
then have two owners.

**D6. The literal `{"canonical", "active"}` in the retained-consumer check stays until the
departure ends.** Narrowing it now would refuse an adopter whose retained page's current owner is
`active`, which this Change may not do. The step that removes the departing rows after 0.2.0 narrows
it; the docs plan records that step as the departure's completion.

## Risks / Trade-offs

- **A consumer of `agent_guidance.sources[].sections` breaks** → the field is product protocol, not
  adopter data; the packaged Skill is the only in-tree consumer and changes in this Change; the
  proposal marks the removal **BREAKING**.
- **The history page stays at a departing state** → `docs/history/docs-topology-contract-20260708.md`
  is a verified retained original whose working bytes must equal its Git origin; rewriting its front
  matter would fail `retained_origin`, and its taxonomy row must agree with the page, so both keep
  `superseded`. It is the one page that remains departing after the migration, and it retires
  through its recorded exit condition.
- **A page whose `Status:` paragraph does not follow its state** → the docs gate refuses a visible
  state that contradicts metadata, so the repair rewrites both in one edit and the proof runs after
  the apply.
- **The two obligations could be forgotten after 0.2.0** → the plan names the departure's removal as
  part of the state vocabulary step; the obligation names and the list removal are one edit.

## Migration Plan

1. The Change lands the declaration, the readers, the repair handlers and the reporting obligations;
   every verdict on every repository is unchanged.
2. In the same lane, `ethos lane repair-paradigm` previews ETHOS's own edits; the Change reads the
   full list, then applies it. The proof runs on the applied tree, and the docs gates report no
   departing state on authored pages and no retired relation; the one verified retained original
   keeps its captured bytes and its taxonomy row.
3. After 0.2.0, the step that removes the departing rows also arms the two obligations and narrows
   the retained-consumer literal. No repository is refused before that step.

Rollback: the Change is one commit; reverting it restores the earlier declaration, and a migrated
page's state and `Status:` line revert with it. No data or runtime state moves.

## Open Questions

None that would change the specs or the approach.
