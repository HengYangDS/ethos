## MODIFIED Requirements

### Requirement: Cyclopts And API Own Interface Semantics

The operation catalog SHALL declare the name, parameters, help and selection of every command but
the `mcp` transport launcher once, for the root commands and the group commands alike; Cyclopts
SHALL render them through one generic adapter, and the in-process operation API SHALL select
through the same catalog. ETHOS SHALL NOT maintain a parallel command registry, lazy report-handler
DSL, re-export facade, or command-shaped quality plane.

#### Scenario: A command signature changes

- **WHEN** a public operation changes its parameters or help
- **THEN** CLI, SDK metadata, generated docs, and protocol projections derive from the same
  operation declaration
- **AND** a root operation's keyword signature that differs from its request model fails the catalog
  table test

#### Scenario: ETHOS runs from an installed wheel

- **WHEN** the package runs outside a source checkout
- **THEN** packaged lifecycle and gate resources remain available
- **AND** command discovery still comes from the catalog and Cyclopts declarations, not a packaged
  command registry

#### Scenario: The command reference is generated from the command tree

- **WHEN** the catalog changes a command, its parameters or its help
- **THEN** `docs/reference/commands.md` is rendered again by Cyclopts' own documentation generator
  from the whole command tree, the hidden groups included, under the page's front matter and
  header
- **AND** `.gitattributes` marks the page `linguist-generated`, so the formatters and the prose
  gate leave its bytes to the generator and the page-length ceiling does not bind it
- **AND** a committed page that differs from a rendering in a fresh process fails the repository's
  architecture tests, which name the command that renders it
