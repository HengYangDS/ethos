# Proposal

## Why

The owner chose git-bug as the issue carrier of every governed repository (2026-12-09): issues,
comments, labels and status live in Git under `refs/bugs/*`, with their authors under
`refs/identities/*`, and work with no remote. ETHOS refuses them today. Its one ref resolver knows
branches and tags only, so the push admission blocks a plain `git push` of either namespace as an
unknown ref, while `git-bug push` never meets that gate: its transport does not run the `pre-push`
hook. A rule that its main writer never meets states one thing and observes another; the carrier
cannot become the fleet's without ETHOS knowing what these refs are.

## What Changes

- The two namespaces become one declared ref class, issue data, that the shared resolver names.
- The push admission admits a creation or a fast-forward of that class by name and judges none of
  its objects: the carrier writes unsigned operation commits with no message and no baseline by
  design, so the commit checks that govern branches do not apply. A deletion or a rewrite of issue
  data stays refused, as it is today.
- ETHOS's own publication stays unable to target issue data: the class is not publishable, so no
  publication leases these refs, and a stale issue ref can never fail a branch or tag publication.
- Nothing else changes: refs outside branches, tags and the two namespaces stay unknown and refused,
  ETHOS calls no git-bug command, and git-bug is not an ETHOS dependency.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: a new requirement beside "Strict remote publication admission" names
  issue data as a known ref kind whose creations and fast-forwards a push admission admits by name,
  and which ETHOS never publishes.

## Impact

- Code: the ref resolver and the branch-role constants
  (`src/ethos/repository/release/publication.py`, `src/ethos/contracts/branch/roles.py`) and the
  push admission (`src/ethos/adapters/admission/publication.py`), with one test per changed path and
  one real push to a bare repository.
- Verdicts: a creation or a fast-forward of `refs/bugs/*` or `refs/identities/*` turns from
  blocked to admitted; every other verdict stays as it is, which a replay of the publication suite
  shows.
- Governed repositories receive it through their normal ETHOS supply update; none writes a file.
- Out of scope: migrating ETHOS's `defects/` entries into the carrier (a later Change), pushing
  issue data to a Forge and any bridge to a Forge's tickets (each asked of the owner), a history
  rebuild that keeps issue refs, and a key in `.openspec.yaml` that names the issues a Change
  answers.
