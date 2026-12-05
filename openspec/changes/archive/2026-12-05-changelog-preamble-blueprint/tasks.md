# Tasks

## 1. One declaration

- [x] 1.1 Declare the sentence once as `[release] changelog_preamble` in the paradigm, and read it
      through `ReleaseConventions`. Done when the declaration is the only place the sentence's text
      appears in the product.
- [x] 1.2 Enter `changelog-preamble` in the paradigm's `reporting` list. Done when the obligation
      reports without blocking and the report names its repair.

## 2. One check

- [x] 2.1 Judge only the preamble, the text before the first `## ` heading: report a gap when it
      lacks the declared sentence after whitespace normalization, or links a versioned Keep a
      Changelog or Semantic Versioning page. Done when both cases report and a compliant preamble,
      with or without local sentences, does not.
- [x] 2.2 Have `ethos adopt create` write the blueprint — title, declared sentence, `[Unreleased]`.
      Done when a formed repository reports no preamble gap.
- [x] 2.3 Seed the blueprint from one owner: the paradigm's repair of an absent changelog, formation
      and the test fixture all read `new_changelog()`. Done when a repaired repository and a formed
      one both report no preamble gap, and no other module spells the text.

## 3. Compliance

- [x] 3.1 Replace ETHOS's own changelog preamble with the declared sentence, keeping the local
      lines about Conventional Commits and history. Done when ETHOS reports no preamble gap and
      Prettier accepts the file.
- [x] 3.2 Add the regression cases: a versioned link, a missing sentence, a compliant preamble, and
      a formed repository. Done when each case fails on its own defect and the formed case passes.
- [x] 3.3 Record the change in the release notes. Done when `CHANGELOG.md` names it under
      `[Unreleased]`; the release cut moves it into its dated section.

## Workflow follow-up

- Each governed repository replaces its preamble in its own Change, guided by the reported gap.
  This Change makes the gap visible; it does not edit another repository.
