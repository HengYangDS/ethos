# Design

## Context

See `proposal.md` — Why.

Three module constants carry the documentation facts ETHOS gates enforce:

| Constant | File | Value |
| --- | --- | --- |
| `REQUIRED_DOCS` | `src/ethos/repository/audit.py:35` | 19 required document paths |
| `REQUIRED_PROJECTIONS`, `REQUIRED_OWNER_ANCHORS`, `DESIGN_OWNER`, `REQUIRED_PROJECTION_ANCHOR` | `src/ethos/repository/design/integrity.py:16-36` | 4 paths, 7 anchors, 1 path, 1 anchor |
| `_INDEX_NONBLANK_LINES` | `src/ethos/repository/registry/docs/health.py:37` | 100 |
| `REQUIRED_FIELDS`, `DEFAULT_STATE_VALUES`, `DEFAULT_ROLE_VALUES`, `DEFAULT_ALLOWED_STATES`, `DEFAULT_ALLOWED_ROLES`, `RESERVED_STATE_VALUES` | `src/ethos/repository/registry/docs/registry.py:37-65` | 4 fields, 6 states, 14 roles, 2 reserved states |

`DocumentConventions` in `src/ethos/contracts/paradigm/declaration.py:205` held only
`decision_record_name: str` at the base. The model rejects unknown keys (`extra="forbid"`), so a
`[documents]` extension lands in the same commit as the new fields.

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

### 2. The required set is one ordered tuple; the owner facts are their own table

`[documents].required` is an ordered tuple of paths, so audit iterates exactly the order it did
before and the gap order is unchanged. The design owner's facts (path, anchors, projections and
the projection anchor) sit in `[documents.design_owner]` as one `DesignOwner` model, because they
belong to one subject and every one of them is about the contract, not about the required set.
Alternative: a row object per required document carrying a role or an index flag. Rejected: no
consumer reads either field today, so it would add a shape with no reader; the plan's later step
that classifies the three index READMEs adds its own declaration when it has one.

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

Other gate modules already call `load_repository_paradigm()` (`release/changelog.py`,
`policy/rules/compile.py`, `release/identity.py`), and each is a module-level or call-time read of
the packaged file. `audit.py` and `integrity.py` did not import it at the base, so this Change adds
the import to both and reads `.documents.required` and `.documents.design_owner` where the constants
stood. Alternative: a helper in `src/ethos/repository/paradigm/documents.py`. Rejected for this
Change: `documents.py` already handles decision-record grammar; mixing it with required-doc
constants would widen its scope without a clear benefit.

### 5. TOML rows reproduce today's exact values

The 19 `REQUIRED_DOCS` paths become `[documents].required`; `DESIGN_OWNER`, the 7
`REQUIRED_OWNER_ANCHORS`, the 4 `REQUIRED_PROJECTIONS` and `REQUIRED_PROJECTION_ANCHOR` become
`[documents.design_owner]`. The unit test asserts the exact 19-path tuple and the exact anchor and
projection tuples against the values this Change removed, so a swapped, duplicated or dropped path
fails. This is the acceptance condition for the "no verdict change" claim.

### 6. Role homes are declared but not enforced

`[documents.role_homes]` holds the seven names decided on 2026-12-10. No gate reads them in this
Change: the enforcing check comes from `direction-carriers` step 5, after 0.2.0. Declaring them
now makes C4 and the fleet step findable from the paradigm without a source-search.

### 7. The metadata fields and the state and role vocabularies are declared, not created

`[documents]` gains `metadata_fields` (`subject`, `role`, `state`, `relations`), `states`, `roles`
and `reserved_states`. The readers take them from the declaration: `build_docs_registry` copies
the declared fields, `docs_health_report` reports a page that lacks one, `front_matter_ok` (called by
the repository audit) holds a required document to them, and `allowed_states`, `allowed_roles` and
the visible-status check read the states and roles. A repository's `docs/_meta/taxonomy.toml` keeps
today's precedence: a declared `[states].allowed` replaces the default states and `[roles].allowed`
extends the declared roles, and the reserved states are subtracted after either choice. The plan's
step names the metadata and state vocabularies, and a repository cannot see what a page may state
without reading product source. Alternative: leave the tuples in the module. Rejected: that keeps
the last three product constants the step names.

The readers still read the four fields by name: `subject` is identity, `role` and `state` are
checked against their vocabularies, `relations` is a mapping that may be empty. The declaration
may add a field, which every page must then carry, but it cannot drop one of the four, and a
reserved state cannot also be a declared state; the model refuses either, so a declaration the
readers cannot honour never loads.

ETHOS's own taxonomy listed the six default states and 13 of the 14 default roles, and two pages
restated the states, the reserved values and the metadata keys. With the declaration as the owner,
those copies are removed or point to it: the taxonomy keeps its retained rows only, and
`docs/README.md`, `docs/_meta/README.md` and the docs registry's decision-record table name the
declaration instead of its values. The decision-record form keeps its key table, because it gives
each key the value a record carries; a Change that adds a field adds its row there. ETHOS's
verdicts do not change: the taxonomy's states equalled the declared states, and its roles were a
subset of the declared roles, which a taxonomy can only extend.

## Risks / Trade-offs

- **A path is missed, duplicated or swapped.** Mitigation: the unit test asserts the exact 19-path
  tuple, the exact 7 anchors and the exact 4 projections, so a duplicate that keeps the count
  fails; CI catches it before archive.
- **Two required paths sit outside the seven role homes.** `docs/history/README.md` and
  `docs/concepts/kernel-model.md` are required today, and `history` and `concepts` are not among
  the role homes. No gate enforces the homes in this Change. The step that enforces them
  (`direction-carriers` step 5) must absorb or move those two pages first, or ETHOS's own tree
  fails the day that check lands; the plan already names `concepts` for absorption in C7.
- **`load_repository_paradigm()` is called outside an invocation context.** The call in
  `src/ethos/repository/release/configuration.py` is at module level. The same pattern for
  `audit.py` and `integrity.py` would fail in the same cases; both are called from gate functions
  that already hold a context, so the risk is the same as today.
- **A repository could now raise its index ceiling.** That is the parameter mechanism's contract:
  a higher value needs a reason and stays within the bound of 500. No governed repository declares
  one today, so no verdict changes.
- **A taxonomy that lists a reserved state still passes.** It does not: `allowed_states` subtracts
  the declared reserved states after the taxonomy replaces the default, as the constant did before.
  The new test holds both halves.
- **Some values keep a meaning in code.** A `canonical` or `active` page needs reader guidance,
  `evidence` and `history` are observational, and a decision record is `canonical`. The declaration
  lists what a page may state; it is not a switch for those meanings. Removing such a value from it
  stops pages from stating it, which is a breaking change made in a Change, not a tunable.

## Review Record

Read cold by an independent reviewer that had not seen the change (2026-12-11), against base
`f7426e470` and head `6b8662082`. Seven findings, each answered here or in code.

1. **The requirement claimed no second list, while two other modules still name the owner path.**
   Answered in the spec: the sentence now binds the audit, design-integrity and docs-health checks.
   `repository/context.py` and `policy/rules/compile.py` keep their copies for their own purposes,
   as Risks names.
2. **Decision 2 described a row model that does not exist.** Answered in this design: the required
   set is one ordered tuple, and the owner facts are the `[documents.design_owner]` table.
3. **The acceptance test was weaker than claimed.** Answered in code: the unit test asserts the
   exact 19-path tuple, the exact 7 anchors and the exact 4 projections.
4. **`projections` admitted an empty list.** Answered in code: `min_length=1`, and a validator
   keeps `front_matter_exempt` among the projections.
5. **The rationale misnamed which modules already import the paradigm.** Answered in this design.
6. **The front-matter exemption was a new literal.** Answered in code: `front_matter_exempt` is
   declared in `[documents.design_owner]`, validated against the projections, and read by the
   check instead of a constant.
7. **Two required paths sit outside the seven role homes.** Recorded in Risks: the step that
   enforces the homes must absorb or move them first.

The reviewer could not run the gate suite; the equivalence of the moved values rests on the base
and head reads, the exact-tuple test, and the single gates run on the lane head.

A second reviewer read the vocabulary slice cold (2026-12-11, commit `1c9d6d457`). Six findings:

1. **`front_matter_ok` kept its own copy of the four fields.** Answered in code: it reads
   `metadata_fields`.
2. **ETHOS's taxonomy and two pages restated the declared values.** Answered in decision 7: the
   copies are removed or point to the declaration.
3. **The declaration looked tunable while the readers read the four fields by name.** Answered in
   code and decision 7: the model refuses a declaration that drops one, or that reserves a declared
   state; Risks names the values that keep a meaning in code.
4. **The test restated the implementation instead of proving the readers follow the
   declaration.** Answered in code: `tests/unit/governance/test_docs_vocabulary.py` hands the
   readers a changed declaration and sees their verdicts follow it.
5. **A scenario named the registry where docs health does the check.** Answered in the spec.
6. **Decision 7 missed the visible-status reader, and the proposal's Impact was stale.** Answered
   in this design and the proposal.

A third reviewer read that answer cold (commit `b5a521ab4`). Five findings and one wording note:

1. **No case showed the registry copying an added field.** Answered in code: the test also writes
   a page that carries the added field and sees it pass both checks.
2. **The spec named design integrity where the repository audit calls `front_matter_ok`.**
   Answered in the spec and in decision 7.
3. **The decision-record form still named its keys with "no other".** Answered in
   `docs/governance/docs-registry.md` and decision 7: the form names the declared fields as its
   source, keeps its table for the values a record gives each key, and a Change that adds a field
   adds its row there.
4. **A task number named a different task after the proof moved out.** Answered in `tasks.md`: 3.2
   keeps its line without a box and says where the proof went, and the review is 3.3 again.
5. **The taxonomy comment said a `[states]` table would narrow the states.** Answered there: it
   replaces them.
6. **"Equal to the defaults" was inexact for the roles.** Answered in decision 7.

## Open Questions

None. The three decisions deferred in the design draft ("front-matter keys", "README ceiling exact
count", "retained rows vs absorbed pages") are settled:

- The metadata fields a page carries are `[documents].metadata_fields`: `subject`, `role`, `state`
  and `relations` (decision 7).
- The index ceiling is the new parameter `size.index_nonblank_lines`, counted in nonblank lines as
  today (decision 3).
- `[[retained]]` taxonomy rows handle page absorption; the `required` tuple handles audit presence.
  They serve different gates and need not share a mechanism.
