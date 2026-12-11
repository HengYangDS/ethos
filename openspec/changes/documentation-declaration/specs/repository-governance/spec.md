## MODIFIED Requirements

### Requirement: A directory README is its index

Every README.md that the docs registry admits SHALL declare `role: index` and hold its directory's
purpose, scope and navigation to its children within the repository's index ceiling, the paradigm
parameter `size.index_nonblank_lines` (default 100), counted in nonblank lines; policy, procedure,
evidence and history SHALL live on named pages. Docs health SHALL report
`docs_readme_not_index:<path>` and `docs_index_too_long:<path>:<lines>><ceiling>`, neither with an
automatic repair.

#### Scenario: A README carries policy

- **WHEN** a registered README.md declares `role: policy`
- **THEN** docs health reports `docs_readme_not_index:<path>`

#### Scenario: An index outgrows navigation

- **WHEN** a registered README.md declares `role: index` and holds one nonblank line more than the
  repository's index ceiling
- **THEN** docs health reports `docs_index_too_long:<path>:<lines>><ceiling>`

#### Scenario: A short index passes

- **WHEN** a registered README.md declares `role: index`, routes to its children and holds at most
  the repository's index ceiling in nonblank lines
- **THEN** docs health reports no README role or length gap
