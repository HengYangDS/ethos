# Design

## Context

See the [proposal](proposal.md). Read at the base `33fadb0ca`:

- The root catalog is one declaration, `[root] entry_documents` in
  `src/ethos/contracts/paradigm/paradigm.toml`. The audit admits that list together with protocol
  files, Forge entries, governance roots and the applied module's carriers
  (`_admitted_root_entries` in `src/ethos/repository/paradigm/report.py`). Any other root file is a
  `root-catalog` gap: a name a tool reads moves to its configuration carrier, and any other is
  removed or moved under a product directory. Root directories that do not start with a dot belong
  to the product and are not reported.
- `ethos lane prewrite` asks the same function through `paradigm_path_gaps`, so one catalog entry
  admits the file for both the audit and the write.
- The naming rule does not judge root files; it takes the same list as fixed names (`_fixed_names`
  in `src/ethos/repository/paradigm/names.py`), which spares a `CITATION.cff` below the root from
  the kebab-case rule.
- `rg ACCESSIBILITY.md docs openspec/specs src tests` finds the entry list only in the declaration
  and in the tests that exercise it; no page restates it.

## Goals / Non-Goals

Goals:

- A governed repository may track `CITATION.cff` at its root without a `root-catalog` gap, and
  prewrite admits it.

Non-goals:

- Requiring the file. `required_documents` keeps its three entries.
- Reading the file's fields, generating one, or verifying a Forge's citation display.

## Decisions

- **The declaration alone gains the name.** No second list, no new obligation, no configuration
  key: the audit, prewrite and the naming rule already read `entry_documents`. The specification
  defers the list to this catalog, so the Change carries no delta (`skip_specs: true`), as the
  community health documents did on 2026-11-11.
- **Not required.** A citation file states how a repository is cited, which a repository without
  citable material cannot fill meaningfully; requiring it would force a fabricated citation. The
  test asserts both halves: the file is admitted, and a tree without it reports no gap for it.
- **The canonical spelling only.** A root `citation.cff` is still a `root-catalog` gap: no Forge
  reads that spelling, so admitting the fixed name alone keeps the file meaningful.

## Risks / Trade-offs

- **A larger root.** The catalog admits one more optional file, so a misnamed or unrelated
  `CITATION.cff` is no longer refused.
- **No text check reaches the file.** Formatting selects files by extension and `.cff` is not
  among them, so neither Prettier nor the YAML, encoding or layout checks read it, although its
  content is YAML. An invalid citation file stays the repository's concern; a later Change may
  hand `.cff` to the YAML formatting and validation path.
- **No Forge verification.** Admission says the name is allowed at the root; whether GitHub renders
  it is unverified and out of scope.
