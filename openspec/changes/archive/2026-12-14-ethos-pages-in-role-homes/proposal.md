# Proposal

## Why

DR-0044 gives each document role one home, and the paradigm now declares the table. Three of
ETHOS's own pages sit outside their role's home: the reference page
`docs/architecture/generated-artifact-topology.md` and the explanation pages
`docs/governance/provenance-and-attestation.md` and `docs/governance/evolution-campaign.md`. ETHOS
is the table's first reader, and its own pages follow it before other repositories move theirs.

## What Changes

- `docs/architecture/generated-artifact-topology.md` moves to `docs/reference/`.
- `docs/governance/provenance-and-attestation.md` moves to `docs/architecture/`.
- `docs/governance/evolution-campaign.md` moves to `docs/architecture/learning-relations.md`, the
  name of its subject `ethos:learning-relations`.
- Every link to the three pages, the indexes of the three directories, the paradigm's `required`
  list and its test follow the moves. DR-0006's two links take the new path, a repair with no
  change of meaning.
- No page's content, role or subject changes, and no gate changes its verdict.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement names these paths, and the Change sets `skip_specs: true`.

## Impact

- `docs/`: three moves, the links to them and from them, and three directory indexes.
- `src/ethos/contracts/paradigm/paradigm.toml`: the `required` list;
  `tests/unit/contracts/test_repository_paradigm.py`: the list it reads back.
- Out of scope: the moves of other repositories, which stay in their own lanes, and the check after
  0.2.0.
