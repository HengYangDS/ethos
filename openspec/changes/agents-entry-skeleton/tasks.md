# Tasks

## 1. One declaration

- [x] 1.1 Declare the paragraph once as `[root] agents_entry` in the paradigm, and read it through
      `RootCatalog`. Done when the declaration is the only place the paragraph's text appears in the
      product.
- [x] 1.2 Enter `agents-entry` in the paradigm's `reporting` list. Done when the obligation reports
      without blocking and the report names its repair.

## 2. One check

- [x] 2.1 Judge the entry's opening, the text before its first `## ` heading: report a gap when it
      lacks the declared paragraph after whitespace normalization. Done when a missing paragraph
      reports, a compliant opening with local sections does not, and a paragraph after the first
      heading reports.
- [x] 2.2 Have `ethos adopt create` write `# Agent Entry` and the declared paragraph, deleting
      `_AGENT_ENTRY`. Done when a formed repository reports no `agents-entry` gap.

## 3. Compliance

- [x] 3.1 Make ETHOS's own `AGENTS.md` carry the declared paragraph, keeping its local sentences.
      Done when ETHOS reports no `agents-entry` gap and Prettier accepts the file.
- [x] 3.2 Add the regression cases: a missing paragraph, a paragraph after the first heading, a
      compliant opening with local sections, and a formed repository. Done when each case fails on
      its own defect and the formed case passes.
- [x] 3.3 Record the change in the release notes. Done when `CHANGELOG.md` names it under
      `[Unreleased]`; the release cut moves it into its dated section.

## Workflow follow-up

- Each governed repository prepends the declared paragraph in its own Change, guided by the
  reported gap. This Change makes the gap visible; it does not edit another repository.
