# Design

## Context

See the [proposal](proposal.md) and the delta. Read at the base `6abe2b33f`:

- The root catalog is one declaration, `[root] entry_documents` in
  `src/ethos/contracts/paradigm/paradigm.toml`. The audit admits exactly that list plus protocol
  files, Forge entries, governance roots and the applied module's carriers
  (`_admitted_root_entries` in `src/ethos/repository/paradigm/report.py`), and reports every other
  root entry as `root-catalog`; its repair removes the entry or moves it under a product directory.
- The paradigm report's fixed names take the same list (`_fixed_names` in
  `src/ethos/repository/paradigm/names.py`), so an entry document is exempt from the kebab-case
  rule without a second declaration.
- `rg ACCESSIBILITY.md docs openspec/specs src tests` finds the entry list only in the declaration
  and in the tests that exercise it; no page restates it.

## Goals / Non-Goals

Goals:

- A governed repository may track `CITATION.cff` at its root, so the file GitHub and the Citation
  File Format name is admitted and no `root-catalog` gap refuses it.

Non-goals:

- Requiring the file. `required_documents` keeps its three entries.
- Reading the file's fields, generating one, or verifying a Forge's citation display.

## Decisions

- **The declaration alone gains the name.** No second list, no new obligation, no configuration
  key: the audit and the naming rule already read `entry_documents`, so one entry carries both
  consequences. A repository that tracks the file passes; one that does not is unchanged.
- **Not required.** A citation file states how a repository is cited, which a repository without
  citable material cannot fill meaningfully; requiring it would force a fabricated citation. The
  delta states the absence case so the choice stays falsifiable.
- **The canonical spelling only.** `citation.cff` passes the kebab-case rule but no Forge reads it;
  admission of the fixed name alone keeps the file meaningful.

## Risks / Trade-offs

- **A larger root.** The catalog admits one more optional file, so a misnamed or unrelated
  `CITATION.cff` is no longer refused. The file's schema is the Citation File Format's and ETHOS
  reads none of it, so an invalid citation file stays a repository concern.
- **No Forge verification.** Admission says the name is allowed at the root; whether GitHub renders
  it is unverified and out of scope.
