# Tasks

## 1. Declaration and readers

- [x] 1.1 Give `[documents]` its reader rows and departing states: the model refuses a row without a
  role or a path and two rows sharing a role; `paradigm.toml` declares the nine existing roles with
  their whole pages plus `writing`, and the four departing states. Verify: today's paradigm loads;
  a fixture with a duplicate role and one with an empty path are refused; the declared role names
  keep the nine the context emitted before and add `writing`.
- [x] 1.2 Emit the agent guidance from the declared rows: `repository_context` returns `origin`,
  `role`, `source`, `path`, `sha256`, `nonblank_lines` per row and no `sections`, and the packaged
  Skill tells agents to open the whole page. Verify: `tests/unit/repository/test_context.py` pins
  the rows and the absence of `sections`; the installed product emits the same paths and digests.

## 2. States and normativity

- [x] 2.1 Make the lifecycle vocabulary the declared one: `states` is `canonical` and `archived`;
  `allowed_states` admits the departing values beside them; `requires_reader_guidance` reads
  `canonical`. Verify: a page at `active` still reports no `invalid_state`; a page at a reserved
  value is still refused; the docs-health tests pass.
- [x] 2.2 Retire `canonical_for` from the design checks: the owner's front matter must be
  `state: canonical` and the projections' `state: canonical` with their `projects` relation, and
  neither check reads the retired key. Verify: `tests/architecture/test_product_design_contract.py`
  passes on a tree without the key; the projection-front-matter test fails when a projection is at
  `active`.
- [x] 2.3 Remove plan discoverability from the hand-kept index: `plan_index_gaps` and its call leave
  docs health, the `docs-registry` portability sentence stops promising it, and `CHANGELOG.md`
  records it. Verify: the docs-health report has no `unindexed_plans` field; no test asserts it.

## 3. Repair

- [x] 3.1 Report the two departures: `document_gaps` yields `document-state-departed` for a
  departing state and `document-relation-departed` for the retired key, each with its repair, and
  both obligations are named in `reporting`. Verify: a fixture page with `state: active` and a
  fixture page with `canonical_for` each produce their gap, the report's verdict passes, and
  `reported_gaps` names them.
- [x] 3.2 Repair both departures: the handlers rewrite the `state:` line, the matching `Status:`
  paragraph and the `relations` block (`relations: {}` when the key was alone), and leave every
  other line unchanged. Verify: a unit test feeds each shape in and asserts the exact text out;
  `lane repair-paradigm --apply` on a fixture writes the expected page.

## 4. ETHOS's own tree

- [x] 4.1 Migrate the tree through the preview: `ethos lane repair-paradigm` reports every edit,
  the list is read, then applied. Verify: no authored page under `docs/` declares a departing state
  or `canonical_for`; the one verified retained original keeps its captured `superseded` bytes and
  its taxonomy row, because a rewrite would contradict its Git origin and the row must agree with
  the page.
- [x] 4.2 Prove the migrated tree's docs: `docs_health_report` reports no `invalid_state` and no
  departing value, `design_integrity_report` passes, and `repository_paradigm_report` reports no
  departing gap. Verify: the three reports run on this tree, and the full gate set passes.
  Evidence (head `ea595312f`): docs health `pass`, design integrity `pass`, paradigm report `pass`
  with empty `required_gaps` and `reported_gaps`, `audit_for_root` `pass`; the full gate set is
  recorded under 5.1.

## 5. Verification

- [x] 5.1 Run the Change's static checks on its head: formatting, lint, `openspec validate --strict`,
  the fast gate batch and the affected test modules. Verify: every command exits zero and the gate
  reports record `pass`. Evidence (head `ea595312f`): `nox -s lint` successful (1151 files
  formatted), `mise run check` `passed` with no changed paths, `openspec validate --strict` valid,
  `ty` gate report empty, `tests/architecture` 333 passed, `tests/unit/repository`
  `tests/unit/contracts` `tests/unit/governance` 1542 passed, and the host gate batch `pass`.

## Workflow follow-up

- The Change's archive, full proof, landing, runtime reinstall and publication run outside this
  list; each is recorded in the lane when it happens.
- After 0.2.0, the departure completes: remove the `[[documents.departing]]` rows, arm both
  obligations, and narrow the retained-consumer literal from `{"canonical", "active"}` to
  `{"canonical"}`. The docs plan (plan row C4 and §3) names this step as the vocabulary's
  completion.
- C10 writes the role, state and language vocabulary into the Product Design Contract and the
  `docs-registry` page; C7 moves ETHOS's four pages outside the seven role homes; C9 is the fleet
  wave. None is built here.
