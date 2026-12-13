# Proposal

## Why

A documentation change can pass the fast docs gates — `docs-registry`, `markdown-links`,
`markdown-lint`, `prose` — while a page the wheel ships links a page it does not ship. `markdown-links`
reads the checkout, where both pages exist; only the installed-navigation test, which runs inside the
full proof, read the shipped subset. The Change `documentation-vocabulary-text` hit exactly this: two
links from the shipped Docs Registry page to decision records passed the fast gates and failed the
proof.

## What Changes

- The Docs Registry report gains one check: every relative link in a shipped Markdown page that is not
  titled `source-only` SHALL resolve inside the shipped resource set, followed as the installed
  package lays it out, and each unresolved link is reported as
  `installed_navigation_unresolved:<page> -> <href>`. A `source-only` link names its source in its
  text, else it is reported as `installed_navigation_unlabelled:<page> -> <href>`. A manifest or page
  that cannot be read is reported as `installed_navigation_unknown:<path>`.
- The check reads the wheel's own declaration, its `packages` and `force-include` table, so it covers
  what an installed consumer receives. `ethos.repository.release.resources` becomes the one reader of
  that table for the check, the test selector and the gate-input key.
- The navigation test that held this property is retired; the gate is its one owner.
- The `docs-registry` input statement names `pyproject.toml`, so a reused result is keyed by the
  declaration the check reads.
- No adopter obligation is added: a repository whose package ships nothing below ETHOS's resource root
  reports nothing, and `source-only` keeps its meaning.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: the Docs Registry's reported checks grow by required installed navigation.

## Impact

- `src/ethos/repository/registry/docs/installed.py` (new) and `health.py`: the check and its place in
  the report.
- `src/ethos/repository/release/resources.py`: the one reader of the wheel table;
  `src/ethos/repository/policy/quality/selection.py`, `src/ethos/application/proof/unexamined.py` and
  `src/ethos/adapters/gates/input_key.py` read through it.
- `src/ethos/contracts/gate-inputs.toml` and `system/gates.toml`: the `docs-registry` statement and
  dimensions.
- `tests/`: a new regression module for the check and one input-statement case; the navigation test
  in `tests/unit/repository/test_context.py` is removed.
- `system/README.md` and `docs/governance/docs-registry.md`: one sentence each on what the gate
  reports.
