# Tasks

## 1. Readiness admits a retag without a release record

- [x] 1.1 `_released` admits a `retag` ref whose original has no release record and keeps the
      maintenance and unqualified refusals for a tag that has one; the
      `rebuild_retag_unreleased` gap retires from `gaps.toml`. Done when the readiness case
      `retag-unreleased` reports `ready_to_rebuild` and a maintenance release record still
      refuses with `retire`.
- [x] 1.2 A tag without a release record re-creates on its mapped target in a rebuild apply, its
      result names the original and the re-created tag object, and no tag is retired: covered by a
      readiness test and an apply test.

## 2. Publication qualifies a rebuilt tag by its rebuild

- [x] 2.1 `_rebuilt_release` answers with the rebuild's applied result when the original has no
      release record, and `accepted_release_source` and `release_publication_selection` map it to a
      `recreated_tag` qualification. Done when a rebuilt tag with no release record publishes
      without reading today's CHANGELOG grammar and a re-created tag that no applied rebuild names
      keeps the current policy.

## 3. One verification per re-tag batch

- [x] 3.1 `repaired_object_provenance` accepts the batch's already-read attestations and its
      verified-repair cache, and `mapped_retag` reads once per batch. Done when a batch of two
      tags that one repair maps reads the attestation set once and resolves both mappings.

## 4. Historical identity of a re-tag

- [x] 4.1 The re-tag's original and re-created tag objects resolve through the historical identity
      reader and its asking head through today's profile; the receipt records both identities. Done
      when a renamed repository's tag plan is admitted and a tag-object disagreement or a head under
      another identity refuses with `git_effect_repository_identity_mismatch`.

## 5. Verification

- [x] 5.1 The focused test files, ruff and the architecture tests pass on the exact committed tree.
- [x] 5.2 A full lane precheck passes for the committed content on one host ticket. Evidence:
      retag-pc1 on head e2b8f297a (tree de6d2331b6a2) under one ticket, queued 00:06:53, admitted
      00:12:23, released 00:51:23: 239 of 583 test files, 4434 passed, 1 skipped, 0 findings.

## Workflow follow-up

- The openai-responses-proxy rebuild and its 136-tag re-tag run in that repository's own lane.
- `history-rebuild-publish`, still unarchived, modifies the readiness requirement this Change adds a
  sentence and a scenario to; its MODIFIED block now carries this Change's version, because the
  post-archive validation refuses a block that would drop the new scenario.
