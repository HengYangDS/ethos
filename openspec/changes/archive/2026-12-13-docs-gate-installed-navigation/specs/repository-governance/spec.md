# Delta for repository-governance

## MODIFIED Requirements

### Requirement: Native Documentation Topology

ETHOS SHALL organize governed documentation by function and authority rather
than by `current`/`future` directory names, and SHALL use one explicit rule for
documentation roots, onboarding placement, and README necessity. The physical
shape of ETHOS's own docs is a product projection; adopter repositories retain
their native subject layout under the portable Docs Registry contract.

#### Scenario: Common docs kernel is audited

- **WHEN** documentation governance audits the repository
- **THEN** it checks declared subjects, purposes, authority and reachable
  relationships without requiring evidence or lifecycle directories
- **AND** product roots remain only for distinct subject responsibilities
- **AND** retained evidence follows its producer, consumer, binding and lifetime
- **AND** no ETHOS extension root is mandatory for an adopter

#### Scenario: First-run guidance is placed by function

- **WHEN** ETHOS has one first-run onboarding document
- **THEN** it SHALL live under the `guides` function root as `docs/guides/quickstart.md`
- **AND** links, stable-path metadata, taxonomy metadata, registry output, and
  command examples SHALL resolve to that path
- **AND** the former onboarding root SHALL not remain as a historical habit or
  redirect root

#### Scenario: A documentation directory needs a README

- **WHEN** a documentation directory is evaluated for a README
- **THEN** two or more immediate navigable children SHALL have a README
  with a local route into the directory's content
- **AND** a directory with one substantive document SHALL not receive a
  placeholder README merely because the directory exists
- **AND** an empty directory or `.gitkeep` SHALL be removed

#### Scenario: Documentation taxonomy is projected

- **WHEN** the Docs Registry reads the ETHOS documentation tree
- **THEN** role, state, subject, and relation metadata are validated by the
  registry owner and directory names express subject/function rather than
  lifecycle state
- **AND** the registry SHALL report missing or invalid metadata, duplicate
  subjects, unindexed plans, and invalid README dispositions
- **AND** the `markdown-links` gate SHALL report broken links

#### Scenario: `current`/`future` roots do not become truth lanes

- **WHEN** ETHOS audits docs topology or scaffolds an adopted repository
- **THEN** ETHOS does not require physical `current` or `future` roots, and does
  not accept `current` or `future` as documentation state values
- **AND** present repository truth is proven by HEAD, authority order,
  contracts, evidence, claims, and proof rather than by directory name
- **AND** proposed behavior and acceptance belong in the selected official
  Change; plans, research and revisit conditions supply linked context only
- **AND** no generic intent directory becomes a second change authority

#### Scenario: Product pseudo-lanes do not become common kernel

- **WHEN** ETHOS reports product extension roots
- **THEN** architecture, concepts, governance, plans, research, guides, and
  metadata roots may appear as product extensions
- **AND** contract and evolution labels do not become mandatory replacement
  roots for the removed `current`/`future` lanes

#### Scenario: Declared normative documentation has a reader route

- **WHEN** the repository declares normative sources inside its configured documentation root
- **THEN** each declared source is reachable from that root's registered README through actual local Markdown links
- **AND** reference links and intermediate directory READMEs remain valid routes, cycles terminate, and fenced examples do not become navigation
- **AND** missing routes are reported without absorbing sources outside the documentation root or changing source bytes

#### Scenario: Shipped documentation navigation resolves

- **WHEN** the repository's Python package declaration ships Markdown pages below the ETHOS resource
  root
- **THEN** the Docs Registry SHALL follow every relative link in a shipped page as the installed
  package lays it out, and SHALL report each one that does not land on something shipped as
  `installed_navigation_unresolved:<page> -> <href>`
- **AND** a link whose title is `source-only` SHALL remain optional and SHALL name its source in its
  text, else the Docs Registry SHALL report `installed_navigation_unlabelled:<page> -> <href>`
- **AND** a declaration or shipped page that cannot be read or parsed SHALL be reported as
  `installed_navigation_unknown:<path>`, never as a pass
- **AND** a repository whose package declaration ships nothing below that root SHALL report no such
  gap
