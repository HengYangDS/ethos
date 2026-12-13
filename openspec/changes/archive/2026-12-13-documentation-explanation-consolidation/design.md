# Design

## Context

At `a837449d3` four pages of ETHOS's documentation sit in first-level directories outside the seven
role homes DR-0042 fixed: `concepts/kernel-model.md`, `history/README.md`,
`history/docs-topology-contract-20260708.md` and `_meta/README.md`. The fourth is the page, not the
taxonomy: DR-0042 keeps `_meta/taxonomy.toml` at the path the tool fixes until the Change it names
for the taxonomy moves it.

Each of the four is a page whose role already has one of the seven homes: an explanation belongs
with the architecture a reader learns the product from; an index belongs beside what it indexes; a
history page is a retained original, and its owner is now a decision record and the registry. The
moves are therefore placements of existing meaning, not new structure.

The `history/` pair is the one retirement in this Change. The taxonomy's own row states the exit:
retire the original together with the index once the terminal plan links its retrieval sections at
their exact Git origins instead. The original's Git object is
`a74d01910e0ce01850ca1b2e224cf126230bb3a3:docs/history/docs-topology-contract-20260708.md`, and its
meaning is held by DR-0011 (portability), DR-0027 (three invariants), DR-0042 (role homes) and the
Docs Registry (the meaning of the document metadata).

## Goals / Non-Goals

**Goals.** Every page of ETHOS's documentation sits under one of the seven role homes; the two
history pages leave the tree with their retrieval routes moved to exact Git origins; the
declarations, the packaged data and the tests name the same paths as the tree.

**Non-Goals.** No new page, no change to what any page says about the product, no move of
`_meta/taxonomy.toml`, and no edit to another governed repository. The role-to-home table stays
with the later check.

## Decisions

### D1. The explanation joins the architecture home

`concepts/kernel-model.md` becomes `docs/architecture/kernel-model.md`, keeping its subject, role,
state and body. The architecture home is where a reader learns ETHOS's model; `concepts/` was a
second name for the same reader's errand.

*Alternative:* the reference home. Rejected: the reference home holds lookup pages whose value is
completeness, and this page explains a model in sequence.

The placement is ETHOS's own and is provisional on the table the later check brings from each role
to its home, as DR-0042 states. If that table places the explanation role elsewhere, the page moves
again in that Change; this record does not decide the table.

### D2. `_meta` keeps only its native input

`docs/_meta/README.md`'s two facts move into the documentation root, beside the role-home table that
already says where the states and roles come from: the taxonomy holds ETHOS's retained originals,
and the document states and roles are the paradigm's `[documents]` declaration. The page retires.
`docs/_meta/taxonomy.toml` stays; DR-0042 keeps it there until the taxonomy's own Change.

*Alternative:* move the page into `decisions/`. Rejected: it indexes a machine-read input, and an
index belongs beside what it indexes.

The directory-entrypoint rule applies to a directory that holds pages. `_meta` will hold one native
input and no page, and the Docs Registry's own text is read again before the page leaves.

### D3. The history pair retires under its stated exit

The superseded original and its index leave the tree. Every page that cited them cites the exact
Git origin with the section it needs:

| Page | Today | After |
| --- | --- | --- |
| the terminal plan, resource-recurrence observation | `../history/README.md#terminal-plan-observations` | the same section at the original's Git origin |
| DR-0011, see-also and references | `../history/docs-topology-contract-20260708.md` | that path at `a74d01910e` |
| provenance and attestation | `../history/README.md` | the README's "Historical Evidence Retrieval" section at `bac73426b6` |

The taxonomy's `[[retained]]` row and the paradigm's `required` row for the index leave in the same
commit; a retained row without its page would fail the retention check.

*Alternative:* keep the pair as retained originals under `decisions/`. Rejected: a superseded
contract is not a decision record, and the rule that history only decreases applies to ETHOS's own
tree as to any governed repository.

### D4. Guides merge only where two pages serve one reader task

A guide is a `how-to` page: one reader, one task, one result. Judged against that rule, the four
pages serve four tasks — a first run that forms or binds a repository and reads proof; sizing the
host declaration on a host that also runs CI guests; setting up independent re-execution under a
second trust identity; cutting a release and activating a second forge. None shares a reader, a
sitting or a result with another, so no pair merges. The rule stays in the Guides index so that a
fifth page which repeats one of the four tasks merges into that page instead.

*Alternative:* merge release and publication with CI guest host. Rejected: one is the release
lead's task and the other the host owner's, and a reader needs one without the other.

### D5. The declarations follow in one batch

The paradigm's `required` and `projections` rows, the packaged resource mapping and the
force-include list in `pyproject.toml`, the taxonomy row, the policy path lists in `surfaces.py`
and `markdown.py`, and the tests that name the moved paths change in one commit with the pages.
A page that moves without its declaration fails the repository audit, and a declaration that names
an absent page fails the same audit in the other direction.

### D6. What this Change does not touch

`docs/research/`, the plans home, the role-to-home table, `docs/_meta/taxonomy.toml`, and the other
governed repositories. Each is owned elsewhere; DR-0042 says each repository moves its own pages.

### D7. The policy path lists follow the retirement

`PRODUCT_SURFACES` in `surfaces.py` and the declared-command prefixes in `markdown.py` named
`docs/concepts` and `docs/history/`. Both names leave with the pages. The repository audit's
`semantic_closure` fails a carrier that still declares a retired path
(`semantic_consumer_superseded`), and a list that outlives its directory would also keep a class of
surface no repository has: D-101 fixed seven homes fleet-wide, with no history home. The one
historical surface left is `openspec/changes/archive/`; any other historical page is read at its Git
origin.

*Alternative:* keep `docs/history/` for a governed repository that has not migrated yet.
Rejected: the fleet wave (C9) removes such directories, the taxonomy may give the history role a
home again only by naming that home, and a constant kept against that possibility would be the
second declaration the Change removes. If the role gains a home, the prefix returns with the
home, from the taxonomy.

## Risks / Trade-offs

- **A link to a removed page survives.** The installed-navigation test and the markdown-links gate
  read the current tree; both run before the archive. Pages the wheel ships link only pages it
  ships, with the `source-only` title. The new Git-origin citations are backticked `commit:path`
  spans, not links, so no page gains a link to a page it does not ship.
- **The entrypoint rule refuses `_meta`.** The Docs Registry is read before the page leaves, and the
  docs-registry gate reports a directory without its entrypoint.
- **Packaging:** the force-include list and `[tool.setuptools]` mapping change together; the
  local-install smoke gate reads the built wheel.
- **The plan's citation changes meaning.** The Git-origin link must land the reader on the same
  section; the anchor is read back in the rendered page before the commit.
- **A repository still carrying `docs/history/` stops being scanned as a historical surface.** The
  prefix leaves with ETHOS's own pages (D7). Until the fleet wave removes such directories, an
  `index.md` under one reads as a hygiene failure and release-surface scanning skips it. No
  repository ships in that window, and the seven homes are law (D-101).
