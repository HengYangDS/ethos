# Design

## Context

See `proposal.md` — Why.

Three module constants carry the documentation facts ETHOS gates enforce:

| Constant | File | Value |
| --- | --- | --- |
| `REQUIRED_DOCS` | `src/ethos/repository/audit.py:35` | 19 required document paths |
| `REQUIRED_PROJECTIONS`, `REQUIRED_OWNER_ANCHORS`, `DESIGN_OWNER`, `REQUIRED_PROJECTION_ANCHOR` | `src/ethos/repository/design/integrity.py:16-36` | 4 paths, 7 anchors, 1 path, 1 anchor |
| `_INDEX_NONBLANK_LINES` | `src/ethos/repository/registry/docs/health.py:37` | 100 |

`DocumentConventions` in `src/ethos/contracts/paradigm/declaration.py:205` today holds only
`decision_record_name: str`. The model rejects unknown keys (`extra="forbid"`), so a `[documents]`
extension lands in the same commit as the new fields.

The README index ceiling is a module constant, `_INDEX_NONBLANK_LINES = 100` in
`readme_role_gaps` (`health.py:286`). The page length ceiling beside it is already a declared
parameter: `docs_length_exceeded_gaps` (`health.py:178`) reads
`repository_resolution(root).values["size"]["document_nonblank_lines"]`, whose `[[parameter]]` row
in `paradigm.toml` declares the default 500 and the bound 1000. The two are different values with
different meanings: one bounds any page, the other bounds a directory index.

## Goals / Non-Goals

**Goals:**

- One place in `paradigm.toml` holds the required documents and role-home names.
- Gates read `paradigm.documents` through `load_repository_paradigm()`, the same import they
  already use; no new context variable.
- The README index ceiling becomes a declared parameter, `size.index_nonblank_lines`, read through
  the same resolution as the page ceiling; `_INDEX_NONBLANK_LINES` is removed.
- No gate changes its verdict on ETHOS's own repository.

**Non-Goals:**

- Generating or enforcing the role-home names (those steps are D-101's later Changes, after 0.2.0).
- A language-variant rule or `ethos adopt` skeleton (proposal names them out of scope).
- Moving or absorbing any page.
- Other modules that name the contract's path for a different purpose. `repository/context.py`
  slices nine reader roles from headings, which is the machine interface plan §4 replaces in the
  contract split; `repository/policy/rules/compile.py` gives each compiled rule its governing
  document as `contract_ref`, one link per rule rather than a list of required documents. Inside
  `integrity.py`, the projection-anchor suffix and the axioms' derivation link are derived from the
  declared owner in this Change.

## Decisions

### 1. Extend `DocumentConventions`, not `RepositoryParadigm`

The required-document lists are documentation vocabulary, not root-catalog facts.
`DocumentConventions` already owns `decision_record_name`; adding the required rows and role homes
there keeps one semantic owner. Alternative: a new top-level field on `RepositoryParadigm`.
Rejected: it scatters
documentation facts across the model and adds an extra TOML key the loader must validate.

### 2. Required documents are typed rows, not a tuple of paths

A `RequiredDocument` row carries the path and an `is_index` flag; that is enough for audit and
integrity to replicate today's tuple look-ups with one typed sequence. It also lets a later Change
add per-row overrides without changing the query interface. Alternative: parallel tuples or a dict.
Rejected: harder to extend and requires callers to zip multiple sequences.

### 3. The README index ceiling is a new `[[parameter]]` row

A tunable value with a default and a bound is what the parameter rows declare, and the requirement
"Tunable values are declared parameters" asks every such value to be declared once and read
through the declaration. The row is `size.index_nonblank_lines`, default 100, unit `lines`, bound
500: a repository may lower it, or raise it with a reason up to the page ceiling's default, beyond
which an index has stopped being navigation. `readme_role_gaps` reads it through
`repository_resolution`, as `docs_length_exceeded_gaps` reads the page ceiling.

Alternatives: reuse `size.document_nonblank_lines`. Rejected: it is 500 and bounds any page; using
it would loosen the index ceiling fivefold. A key inside `[documents]`. Rejected: it would be a
tunable outside the parameter mechanism, so a repository could not declare its own value in
`rules.toml` the way it does for every other tunable.

### 4. Gate callers import `load_repository_paradigm()` and read `.documents` directly

`audit.py` and `integrity.py` already call `load_repository_paradigm()` for other reads (for
example `load_repository_paradigm().release.changelog` in `compile.py`). Adding one read of
`.documents.required_docs` and `.documents.required_projections` follows the existing pattern with
no new mechanism. Alternative: a helper in `src/ethos/repository/paradigm/documents.py`. Rejected
for this Change: `documents.py` already handles decision-record grammar; mixing it with required-doc
constants would widen its scope without a clear benefit.

### 5. TOML rows reproduce today's exact values

The 19 `REQUIRED_DOCS` paths, 4 `REQUIRED_PROJECTIONS`, 7 `REQUIRED_OWNER_ANCHORS`, 1
`REQUIRED_PROJECTION_ANCHOR` and 1 `DESIGN_OWNER` become `[[documents.required]]` rows in
`paradigm.toml`. Each row is typed by `RequiredDocument`, and the schema test verifies that loading
the TOML file produces an identical set to the removed constant. This is the only acceptance
condition for a "no verdict change" claim.

### 6. Role homes are declared but not enforced

`[documents.role_homes]` holds the seven names decided on 2026-12-10. No gate reads them in this
Change: the enforcing check comes from `direction-carriers` step 5, after 0.2.0. Declaring them
now makes C4 and the fleet step findable from the paradigm without a source-search.

## Risks / Trade-offs

- **A row is missed or misspelled.** Mitigation: a schema-level test asserts that each known
  constant path appears in the loaded paradigm's row set. CI catches a mismatch before archive.
- **`load_repository_paradigm()` is called outside an invocation context.** The call in
  `src/ethos/repository/release/configuration.py` is at module level. The same pattern for
  `audit.py` and `integrity.py` would fail in the same cases; both are called from gate functions
  that already hold a context, so the risk is the same as today.
- **A repository could now raise its index ceiling.** That is the parameter mechanism's contract:
  a higher value needs a reason and stays within the bound of 500. No governed repository declares
  one today, so no verdict changes.

## Open Questions

None. The three decisions deferred in the design draft ("front-matter keys", "README ceiling exact
count", "retained rows vs absorbed pages") are settled:

- Front-matter keys come from the existing `DocumentConventions` model and `documents.py`; this
  Change does not alter them.
- The index ceiling is the new parameter `size.index_nonblank_lines`, counted in nonblank lines as
  today (decision 3).
- `[[retained]]` taxonomy rows handle page absorption; `RequiredDocument` rows handle audit
  presence. They serve different gates and need not share a mechanism.
