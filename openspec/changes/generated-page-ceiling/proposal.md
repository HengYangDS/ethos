## Why

The page-length ceiling bounds hand-authored Markdown. A page whose bytes belong to a generator is
not authored, so the ceiling has nothing to protect in it, and a generated command reference of
about a thousand lines is exactly what a complete operation surface renders to. The rule that
lifts the ceiling from such a page has to be in the product before the page lands, because the
installed runtime judges the landing with its own policy: landing the page first stops on
`predecessor_policy_probe_invalid` with `docs_length_exceeded:docs/reference/commands.md:976>500`.

## What Changes

- The documentation length rule skips a tracked page under the documentation root that the
  worktree's bound `.gitattributes` files mark `linguist-generated` or `linguist-vendored`. Every
  other documentation check still reads the page: its metadata, title, command examples and links
  are judged, and the same page without the mark is reported against the ceiling.
- The mark is read once, through the same bound reading that the format, Markdown and prose gates
  already use, so a mark carried only by the Git directory's own attributes, by a configured
  attributes file or by the host's case rule lifts nothing, and a page outside the documentation
  root lifts nothing.
- The docs-registry gate, the governance audit that `ethos prove`, `ethos land` and the
  `repository-audit` gate run, and `ethos status` take the tracked list and the marks from one
  read, so they give one answer.
- The gate input statement names `.gitattributes` and `*/.gitattributes` for the registry, prose,
  Markdown-lint and configuration providers, so a mark change re-keys the gates that read it, and
  names `pyproject.toml` for the schemas provider, which reaches the docs report it composes.
- The repository's document ceiling is not raised for this or any page: `document_nonblank_lines`
  keeps its paradigm default and no `[paradigm.size]` row is declared.

## Capabilities

### New Capabilities

None: the behavior belongs to the existing quality floor.

### Modified Capabilities

- `quality`: the requirement 「Current Markdown stays within one navigable topic」 gains the
  scenario 「A generated page exceeds the ceiling」, which states that the ceiling does not bind a
  marked generated page and that every other documentation check still does.

## Impact

`src/ethos/repository/registry/docs/health.py`, `src/ethos/repository/audit.py`,
`src/ethos/application/docs_registry.py`, `src/ethos/domain/status.py`,
`src/ethos/adapters/repo/git_attributes.py`, `src/ethos/contracts/gate-inputs.toml` and their
tests. No threshold, gate declaration or dependency changes.

Out of scope: the generated command reference page, its renderer and its architecture test. They
land in their own Change after the runtime that carries this rule is installed, which is the
reader-first order that a self-landing needs.
