## Context

See proposal.md for the motivation. What was read on 2026-12-23, without writing: the Git common
directory of each of the 20 governed repositories for `ethos-runtime-python`, `CURRENT` and the
columns of every `leases` table; and the preview of `ethos hook retire-supply` over the projects
folder, which scanned 37 repositories and planned nothing. Each of the 20 pins 0.2.0, but for one on
0.2.0-beta.18.

## Goals / Non-Goals

- Goals: remove each migration whole, with its report field, gap code, tests and documentation.
- Non-Goals: any change to what a current state means, or to the authorized reset.

## Decisions

### D1. An old shape is refused, not guessed

After the removal an old Lease table is `incompatible`, as any other unknown shape is, and names
the same reset. No separate code is kept to recognize it, since recognizing it is most of what the
migration was. The gap `state_schema_migration_required` leaves with it;
`runtime_schema_migration_required` stays, because it names every manifest that this release cannot
read.

### D2. 0.2.0 is the bridge

A repository found later with an old shape installs 0.2.0, which migrates it, and then the newer
release. Keeping the migrations for one more release was rejected: no known repository needs them,
and the bridge stays published.

### D3. The supply command keeps its name and loses its switch

With one mode left, `--release-absent` would select nothing. A command that refuses without its one
switch was rejected. The plan, its digest and the authorized apply do not change.

## Risks / Trade-offs

- [A repository outside the 20 still holds an old shape] → It is refused by name and loses nothing;
  0.2.0 migrates it.
- [A script passes `--release-absent`] → It fails as an unknown option, and the changelog names it.
