# Design

## Context

Three owners decide today whether a tag may be re-created and whether the result may publish.

- Rebuild readiness (`readiness._retag_gaps`/`_released`) refuses a `retag` ref whose original
  has no `release.promote` record (`rebuild_retag_unreleased`), one whose record names a
  maintenance base (`rebuild_retag_maintenance`), and one whose record's head or proof does not
  match the peeled target (`rebuild_retag_unqualified`). The rebuild's own apply re-creates the
  tag object and attests the exact old and new value of every declared ref.
- Publication (`release.mapped_release_provenance` → `_rebuilt_release`) follows a re-created tag
  through its `release:mapped-retag` receipt or the rebuild's pairs to the original's release
  record, and refuses `release_qualification_missing` when the original has none. A receipt makes
  `accepted_release_source` set `recreated_tag`, which skips today's CHANGELOG grammar.
- `land --retag` (`accepted/retag.py`) plans each tag through `_resolve` → `_mapping` →
  `repaired_object_provenance`, which reads the attestation set and verifies every repair again
  per tag. Its plan compiles through `resolve_git_effect_repository`, which reads every revision
  of the effect — the original tag object included — by today's profile identity.

## Goals / Non-Goals

Goals:

- A rebuild record that declares a tag `retag` authorizes re-creating that tag although it has no
  release record, and publication admits the re-created tag on the rebuild's verified result.
- One `land --retag` batch reads the attestation set once and verifies each repair once.
- A re-tag on a renamed repository is admitted when its tag objects carry one historical identity
  and the asking head the current one; the receipt records both.

Non-Goals:

- Replacing a peer's original tag object: an original of an applied rebuild stays unreplaced.
- The rebuild of any adopter repository or the re-tag of its tags, which its own lane runs.
- Any new route for a tag whose original no completed repair or applied rebuild maps.

## Decisions

1. Readiness reads the record as the authorization for a `retag` without a release record.
   `_released` keeps its two refusals for a tag that has a record: a maintenance base and a head
   or proof that does not match. Without a record it yields nothing, because the record itself
   landed through its Change in the accepted head and the apply attests each moved ref. The
   existing refusals for an unaffected target, a tag of a tag, a lightweight tag and a private
   tag message stay. Alternative rejected: an authorization flag beside the record, which would
   create a second authority for the same fact.
2. One qualification concept with two sources. `_rebuilt_release` returns the original's release
   plan when it has one and a `None` plan with the rebuild's applied result when it does not;
   `accepted_release_source` and `release_publication_selection` map the `None` plan to a
   `recreated_tag` qualification carrying the rebuild's result attestation, plan digest,
   mapped value and accepted head. `recreated_tag` stays the one switch that skips today's
   CHANGELOG grammar, so a rebuilt tag and a receipt-bound tag follow one publication path. The
   proof a rebuilt tag needs is the proof of the head its rebuild produced, not the old commit its
   tag peels to, so publication selects that head's proof when the qualification names no release
   record. That head is the one the rebuild's own result put in place, never today's accepted tip:
   a tag qualified from a moving tip would carry a different proof after the next landing and its
   prepared publication would drift. The mapped value must lie under that head, so a re-created tag
   whose commit left the rebuilt line is refused rather than published on the line's proof.
   Alternative rejected: a separate publication predicate for rebuilt tags, which would duplicate
   the qualification.
3. The batch shares one reading of the attestation set and one verification of each repair.
   `repaired_object_provenance` accepts the already-read attestations and the verified-repair
   cache as optional arguments; `mapped_retag` reads once and passes both to every tag's
   resolution. The verification keeps its owner in `repaired.py`; the batch only reuses it.
4. The re-tag's identity is resolved per object age. `resolve_git_effect_repository` gains one
   branch for the re-tag transition: the tag objects resolve through `object_identities`, a tree
   that carries no profile borrowing the accepted line's identity where the object predates
   adoption, and the asking head through `repository_identity`; the plan is admitted when the tag
   objects carry one identity and the head carries today's profile identity. The plan and the
   receipt record the tag identity and the head identity. Alternative rejected: reading every
   historical identity on every operation, which would widen candidate and release admission.
   A tree with no profile cannot be its own identity, and refusing it would keep every tag from
   before adoption untaggable, against the zero-deletion ruling this Change serves.

## Risks / Trade-offs

- A record could declare `retag` for a tag whose re-created object a peer already refuses; the
  readiness refusals and the per-peer publication state still decide, so the tag is re-created
  locally and its publication report names the gap.
- Retiring `rebuild_retag_unreleased` changes a fixed gap that a record could have relied on to
  keep a tag. A landed record cannot rely on it, since readiness refused; the migration is none.

## Migration Plan

None. The gap entry retires from `gaps.toml` with its last producer, and the tests that asserted
it assert the admitted state instead.
