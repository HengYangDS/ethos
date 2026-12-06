# Tasks

## 1. Derivation and its declaration

- [x] 1.1 Add `release_tag_name(root, head)` beside `release_tag_policy` in
      `src/ethos/adapters/repo/release.py` — `v` followed by
      `committed_release_version(root, head)["version"]` — and have `release_tag_policy` compare the
      requested name against it instead of restating the form. Done when the name form appears once
      in the module and the existing changelog tests pass.
- [x] 1.2 In `promote_release`, fill an empty `tag` from `release_tag_name` before
      `ReleaseSelection` is built, skipping the lookup when `head` is empty so
      `release_exact_coordinates_required` still decides. Done when one new regression on the
      accepted fixture previews a tagless request, reports the derived `data.tag`, and writes
      no ref.
- [x] 1.3 State in the `tag` declaration in `src/ethos/contracts/operations/land.py` that the option
      asserts the derived name. Done when `ethos land --help` says so.

## 2. A held tag is not replayed

- [x] 2.1 Read an existing derived tag through the same admission the pre-push hook uses — trusted
      annotated object, exact name, peels to the released head — and read the held facts once in
      `promote_release` for the preview, the `release_tag_already_exists` refusal and the result.
      Done when each fact is read once and `ReleaseSelection.effect` restates none of them.
- [x] 2.2 A repeat of a derived release reports `unchanged`, writes no ref and reports the stored
      request's effect Attestation when it remains. Done when the new repeat regression passes.
- [x] 2.3 A named tag that differs from the derived name blocks with
      `release_tag_version_mismatch` and leaves every ref where it was. Done when the new assertion
      regression passes.
- [x] 2.4 Delete the tag half of `release_maintenance_tag_required`; a base release derives its tag
      like any other, and its identity-transition refusal keeps its own code. Done when the
      maintenance release tests pass with the derived tag and the refusal has its test.
- [x] 2.5 Update the release tests whose expectation moves — the aligned tagless `unchanged` case
      added by `release-unchanged-result` now creates the derived tag — and keep the hook,
      publication and journey tests passing as assertions; the result-word tests move to
      `tests/unit/cli/land/test_release_result.py` to keep each test module within its size
      ceiling. Done when the release test files pass whole in the lane.

## 3. Documentation

- [x] 3.1 In `docs/guides/release-and-publication.md` and
      `docs/reference/integration-and-release.md`, state that the tag is derived from the committed
      version and that `--tag` asserts it. Done when both guides read that way and Prettier and
      Vale accept them.

## 4. Defect record

- [x] 4.1 Correct `defects/release-unchanged-reports-released.md`: the tagless path it reports is
      removed by this Change; it stays open with an empty `fixed_in` until a release carries the
      Change, and its workaround is restated. Done when the entry names `release-tag-from-version`
      and Prettier accepts it.

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing admits
  it; it is no task box.
- The entry's `fixed_in` is set when the release after `0.2.0-beta.13` exists and carries the
  Change.
- Each governed repository's carrier repair and first derived release is its own Change, after ETHOS
  in the owner's order; none is a task here.
