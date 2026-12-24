---
subject: ethos:decision:a-rebuild-moves-its-tags
role: decision
state: canonical
decision_id: DR-0055
decision_status: accepted
date: 2026-12-24
relations:
  current_owner: ../../openspec/specs/repository-governance/spec.md
  updates: DR-0024
---

# DR-0055: A Rebuild Signs and Moves Its Tags Itself, and Keeps Its Originals Until Their End Is Designed

Purpose: preserve why the apply of a history rebuild re-creates tags in its own transaction, why a
rebuild publishes tags before branches and needs no rehearsal peer, and why no command ends the
originals yet.

See also: [DR-0024: History Is Rebuilt Once, Under One Change-Local Record, With Originals Held
Locally](dr-0024-history-rebuild-map.md), whose other decisions stand; [DR-0018: A Historical
Artifact Is Judged by the Attestation Made When It Was
Produced](dr-0018-historical-artifact-attestation.md); the `history-rebuild-apply` OpenSpec Change.

## Context

DR-0024 split the rebuild into two landings and designed the second before its first adopter wrote
a record. Four facts are newer than that design.

- Apart from the record, files in the three repositories that wait for a rebuild quote the object
  IDs of their own tags. A re-tag that signs a tag after the rewrite gives it its ID too late.
- The owner decided on 2026-12-23 that data-department-work-guidelines re-creates both forge
  projects, and its session asked that the old project be renamed first and deleted last. The first
  real publication can then be undone.
- Old tags hold profiles that today's reader refuses: 15 of aigw-cli's 119 and 28 of
  openai-responses-proxy's 135. An effect that reads each of its values cannot move them.
- The 20 governed repositories record 11 repairs, all through `--corrections`, and no re-tag.

A whole rewrite of data-department-work-guidelines in a throwaway copy wrote 6,683 objects in 132
seconds and signed 1,264 commits and 55 tags.

## Decision

- **The apply signs the new tags and moves them with the branches.** It writes each tag object
  before the commits that quote it, and one ref transaction moves the branches and tags and removes
  the retired refs. There are no held `rebuilt/` refs and no re-tag of a rebuild. The rollback is
  the inverse of that transaction, with a record of its own, and an undone rebuild is final.
- **A rebuild's effect reads the repository's identity from the resulting accepted head alone.** Its
  record names every other value.
- **A rebuild publishes tags first, oldest first, and then its branches,** into a peer that
  shows no branch or tag before the first push. No pattern in a forge's error text is read.
- **No rehearsal peer is declared.** The rehearsal is acceptance on a copy with bare repositories.
- **No command ends the originals yet.** They stay in the owner-only side repository, and reports
  say that originals are held locally. Ending them needs readers that accept the result record as
  attested, as DR-0018 does. That is designed after the first rebuild has published, and reviewed 30
  days after its old projects are deleted.
- **The repair of an accepted tip without corrections retires.** `--corrections` stays, since it
  changes identities, which a rebuild refuses. The re-tag keeps its restore from a bundle.

## Alternatives Rejected

- **Hold each tag's rebuilt commit and re-tag afterwards**, as DR-0024 decided: the quote of a tag
  could not be mapped, and a rollback would need one effect for each tag.
- **Replace the corrections repair by the rebuild:** the record would need identity entries, and the
  guarantee that authors stay byte-equal would go.
- **Rewrite with `filter-repo` or `fast-import`:** the first removes every signature and
  maps quoted IDs in messages only; the second signs no commit that had no signature.
- **Send branches first and fall back on a size refusal:** the fallback alone meets every limit, and
  the first order would need patterns of each forge's error text.
- **Delete the originals with `--release` now:** readers would answer unknown afterwards, and later
  proofs of a repository with older archives could be blocked.

## Consequences and Boundary

- A quoted tag, a tag whose profile today's reader refuses and a retired ref all move together, and
  one inverse transaction brings them back.
- A repository keeps its originals locally for an open time. Its disk and its owner carry them, and
  no report may call them purged.
- The record binds rebuilds alone. A repair with corrections and its re-tag keep DR-0018 and the
  accepted specification.

## Evidence and Revisit

- The measured rewrite and the counts of quotes were read on 2026-12-23 with this Change's code, on
  copies or read-only.
- `tests/unit/mutation/test_history_rebuild.py` applies, interrupts, continues, verifies after
  garbage collection and undoes a rebuild with a quoted tag and a retired branch.
- Revisit when the first rebuild has published, to design the end of the originals.
