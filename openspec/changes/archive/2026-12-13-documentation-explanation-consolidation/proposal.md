# Proposal

## Why

The seven role homes of 2026-12-10 (DR-0042) name the first level of every governed repository's
documentation home, and the documentation root of ETHOS now says that ETHOS moves its own pages
outside them in its own lane. Four pages still sit outside: one in `concepts/`, two in `history/`,
and one in `_meta/`. The `history/` pair also carries a retirement condition that is already
met in substance: a superseded original whose meaning DR-0011, DR-0027 and DR-0042 and the Docs
Registry now own, kept in the tree only until the plan links its retrieval sections at their Git
origins. A reader crossing ETHOS's own documentation meets three first-level names the law does not
admit, and the tree keeps a historical page that has nothing left to hold.

## What Changes

- **The explanation moves home.** `docs/concepts/kernel-model.md` becomes
  `docs/architecture/kernel-model.md`. The paradigm's `required` and `projections` rows, the package
  data that ships the page, three tests that name its path, and every page linking it follow.
- **`_meta` keeps only its native input.** The two facts `docs/_meta/README.md` states — the
  taxonomy holds ETHOS's retained originals, and states and roles are the paradigm's declaration —
  move into the documentation root, beside the role-home table that already says where those values
  live. The page retires. `docs/_meta/taxonomy.toml` stays at the path the tool fixes today, as
  DR-0042 requires, and moves in the Change DR-0027 names for it.
- **`history/` retires.** The superseded topology contract of 2026-07-08 and its index page leave
  the tree. Their lasting content is already in DR-0011, DR-0027, DR-0042 and the Docs Registry;
  the exact original stays in Git at `a74d01910e0ce01850ca1b2e224cf126230bb3a3`. Every page that
  linked them now links that origin with the section it cites: the plan's resource-recurrence
  link, DR-0011's two, and the provenance page's. The taxonomy's `[[retained]]` row and the
  paradigm's `required` row for the index leave with them.
- **Guides merge only where two pages serve one reader task.** A guide is a `how-to` page; two
  pages merge only when the same reader does them as one task, in one sitting, with one result.
  Each page that stays is judged against that rule and the judgement is recorded in the design.
- **No page keeps a path the tree no longer has.** The documentation root, the registry's
  references, the plan and the tests are re-read after the moves, and a link check and the
  installed-navigation test prove none survives.

Not a breaking change to any product contract: the paradigm's page list is ETHOS's own
declaration, and no specification names these paths.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes: this Change moves pages, retires two of them, and corrects the
declaration that lists them. The Change sets `skip_specs: true`.

## Impact

- `docs/concepts/kernel-model.md` → `docs/architecture/kernel-model.md`; `docs/history/` removed;
  `docs/_meta/README.md` removed; `docs/README.md`, `docs/guides/README.md`,
  `docs/architecture/generated-artifact-topology.md`,
  `docs/governance/provenance-and-attestation.md`,
  `docs/decisions/dr-0011-documentation-portability.md`,
  `docs/plans/terminal-governance-product-design.md` and
  `docs/research/change-surfaces/peer-mechanisms.md` corrected.
- `src/ethos/contracts/paradigm/paradigm.toml`: `required` and `projections` rows.
- `docs/_meta/taxonomy.toml`: the `[[retained]]` row retires with its page.
- `pyproject.toml`: the packaged resource mapping and the force-include list.
- `src/ethos/repository/policy/surfaces.py` and `markdown.py`: the policy path lists.
- Six test modules that name the moved or retired paths, among them
  `tests/unit/contracts/test_repository_paradigm.py` and
  `tests/architecture/test_product_design_contract.py`.
- Out of scope: `docs/research/`, the plans home and the other governed repositories. Each moves
  its own pages, as DR-0042 states. No publication to either forge.
