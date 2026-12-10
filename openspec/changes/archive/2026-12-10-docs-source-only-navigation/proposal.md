## Why

The archived change `docs-truth-repair` added four links on a shipped page to
`src/` and `openspec/` paths without the `source-only` label. In a source
checkout those links resolve; in the installed wheel the same page is a package
resource whose closure holds neither tree, so
`test_installed_navigation_preserves_required_links_without_source_checkout`
fails with all four as unresolved. The full proof of the archived head reported
the failure after 9,693 passing tests.

## What Changes

- Label the four links on `docs/reference/command-plane.md` with the
  `source-only` title and link text that says so, which is how the other sixteen
  links outside the installed closure already read.

## Capabilities

### New Capabilities

None. The repair restores an existing documentation carrier contract.

### Modified Capabilities

None. No requirement text changes.

## Impact

One page, `docs/reference/command-plane.md`. No code, schema or gate changes.
