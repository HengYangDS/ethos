# Proposal

## Why

A documentation change can pass the fast docs gates — `docs-registry`, `markdown-links`,
`markdown-lint`, `prose` — while a page the wheel ships links a page it does not ship. `markdown-links`
reads the checkout, where both pages exist; only the installed-navigation test, which runs inside the
full proof, reads the shipped subset. C10 hit exactly this: two Registry links to archived Change pages
passed the fast battery and failed the proof.

## What Changes

- The Docs Registry report gains one check: every relative link in a shipped Markdown page that is not
  titled `source-only` SHALL resolve inside the shipped resource set, and each unresolved link is
  reported as `installed_navigation_unresolved:<page> -> <href>`. A `source-only` link names its
  source in its text, else it is reported as `installed_navigation_unlabelled:<page> -> <href>`.
- The check reads the wheel's own declaration, its `packages` and `force-include` table, so it covers
  what an installed consumer receives. One reader of that table serves the check and the test
  selector.
- The navigation test that held this property is retired; the gate is its one owner.
- The `docs-registry` gate also runs when `pyproject.toml` changes.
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
- `src/ethos/repository/release/resources.py` and `src/ethos/repository/policy/quality/selection.py`:
  one reader of the wheel table.
- `system/gates.toml`: the `docs-registry` gate's dimensions and required paths.
- `tests/`: a new regression module for the check; the navigation test in
  `tests/unit/repository/test_context.py` is removed.
- `system/README.md` and `docs/governance/docs-registry.md`: one sentence each on what the gate
  reports.
