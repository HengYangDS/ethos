## Why

DR-0042 names the seven role homes of every documentation home and leaves the table from each
document role to its home to the check after 0.2.0. Each governed repository moves its pages to
the seven homes now, in its own lane, and a move by role needs that table: without it each
repository would place `evidence`, `findings` or `progress` pages by its own reading, and the check
would later find the same role in different homes. The table is a fact of the paradigm, so it
belongs in the paradigm's declaration, where the check will read it.

## What Changes

- The paradigm's `[documents]` table declares `role_home`, the home of each role that has one:
  `policy` in `governance`, `explanation` in `architecture`, `reference` in `reference`, `how-to`
  and `tutorial` in `guides`, `decision` in `decisions`, `research`, `findings` and `evidence` in
  `research`, and `plan` and `progress` in `plans`.
- It declares `companion_roles`: `index`, `template` and `history`. A page with one of these roles
  serves other pages and lives in their home, or directly in the documentation home where DR-0027
  admits it.
- The paradigm refuses to load when a declared role has no home and is not a companion role, has
  both, or names a home that is not one of the seven.
- The Docs Registry states the table's principle and points to the declaration; DR-0042 points to
  the declaration as the table it left open.
- No gate reads the table. Nothing changes for any repository's verdict.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: the requirement "The paradigm declares the documentation role homes and
  required documents" also declares the home of each role and the companion roles.

## Impact

- `src/ethos/contracts/paradigm/paradigm.toml` and `declaration.py`: the two declarations and the
  rule that keeps them one partition of the declared roles.
- `docs/governance/docs-registry.md`, `docs/decisions/dr-0042-seven-role-homes.md` and
  `CHANGELOG.md`: text only.
- Each governed repository's own move to the seven homes follows the table; the moves stay in each
  repository's lane. The check after 0.2.0 reads the table and brings its own report and refusal.
