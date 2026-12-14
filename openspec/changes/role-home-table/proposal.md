## Why

DR-0042 names the seven role homes of every documentation home and leaves the table from each
document role to its home to the check after 0.2.0. Each governed repository moves its pages to the
seven homes now, in its own lane, and a move by role needs that table: without it each repository
would place `evidence`, `findings` or `progress` pages by its own reading, and the check would later
find the same role in different homes. The table is a fact of the paradigm, so it belongs in the
paradigm's declaration, where the check will read it. DR-0044 records the decision and updates
DR-0042.

## What Changes

- The paradigm's `[documents]` table declares `role_home`, the home of each role that has one:
  `policy` in `governance`, `explanation` in `architecture`, `reference` in `reference`, `how-to`
  and `tutorial` in `guides`, `decision` in `decisions`, `research`, `findings` and `evidence` in
  `research`, and `plan` and `progress` in `plans`.
- It declares `attached_roles`: `index`, `template` and `history`. A page with one of these roles
  lives with the pages it indexes, shapes or records, or directly in the documentation home where
  DR-0027 admits it, and a home's own rule still holds.
- The paradigm refuses to load, with `paradigm_role_place_invalid`, when a declared role has no
  place or two, when a role that is not declared is given a home or attached, when a home lies
  outside the seven, or when a role home holds no role.
- DR-0044 records the table and updates DR-0042, whose two passages that it changes are marked. The
  Docs Registry states the table's principle and points to DR-0044.
- No gate reads the table. Nothing changes for any repository's verdict.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: the requirement "The paradigm declares the documentation role homes and
  required documents" also declares the place of each role.

## Impact

- `src/ethos/contracts/paradigm/paradigm.toml` and `declaration.py`: the two declarations and the
  rule that keeps them one partition of the declared roles over the seven homes;
  `src/ethos/contracts/codes/gaps.toml`: the refusal's code.
- `docs/decisions/dr-0044-role-home-table.md`, the marks in `dr-0042-seven-role-homes.md`, the
  decisions index, `docs/governance/docs-registry.md` and `CHANGELOG.md`: text only.
- Each governed repository's own move to the seven homes follows the table; the moves stay in each
  repository's lane. The check after 0.2.0 reads the table and brings its own report and refusal.
