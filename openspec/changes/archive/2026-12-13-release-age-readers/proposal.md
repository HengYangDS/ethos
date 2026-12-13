# Proposal

## Why

Each governed repository declares a release age for its supply in its own Mise configuration, and
four resolvers (Mise, uv, npm, Renovate) each hold their own age and their own exemption list. ETHOS
reads none of them. A resolver that holds another age, or none, goes unseen. A new ETHOS release is
held only by how each session reads the 24 hours, and sessions read it differently. The owner
approved, on 2026-11-30, the four requirement texts this Change carries. One is that ETHOS's own
release waits for nothing unless a repository declares a wait. He asked on 2026-11-19 that the
mechanism land before 0.2.0.

## What Changes

- The audit reports, as a reporting obligation, each resolver in use whose own setting does not
  hold the repository's release age where that resolver reads it. A repository that declares zero
  hours owes no other line. The verdict does not change.
- The paradigm report shows each resolver's native exemption entries, read where the age is
  compared. The paradigm itself holds no entry.
- `ethos lane repair-paradigm --fill <obligation>` plans the repairs a reporting obligation offers
  only on request. `--fill release-age` writes uv's and npm's age and names uv's relock, run
  under Mise's environment, as its follow-up. Without the request nothing new is planned.
- A floor parameter may start at 0. The new floor `supply.ethos_release_age_seconds` defaults to 0,
  so a new ETHOS release waits for nothing. A repository that declares a wait sees the value shown
  and is told that it holds no release.
- Not in this Change: arming the obligation (after 0.2.0, by the release law), a status line for
  reported gaps, and any resolver run inside a repair.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: three added requirements and one modified requirement, as listed above.

## Impact

The paradigm declaration (`src/ethos/contracts/paradigm/`), the paradigm's report, gap and repair
modules (`src/ethos/repository/paradigm/`), the paradigm repair adapter and the lane repair
operation, the gap code registry, the guide's paragraph on where an exemption belongs, and the
changelog. No verdict, required gap or default plan changes on the day of shipping (DR-0035: a
reporting rule is not a new rule of the freeze).
