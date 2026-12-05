# Tasks

## 1. One declaration

- [x] 1.1 Declare the paragraph once as `[root] agents_entry` in the paradigm, and read it through
      `RootCatalog`. Done when the declaration is the only place the paragraph's text appears in the
      product.
- [x] 1.2 Enter `agents-entry` in the paradigm's `reporting` list. Done when the obligation reports
      without blocking and the report names its repair.

## 2. One check

- [x] 2.1 Judge the entry's opening — what follows a leading title, up to the first section heading,
      or the first paragraph of a headingless entry — and report a gap when it lacks the declared
      paragraph after whitespace normalization. Done when a missing paragraph reports, a compliant
      opening with local sections does not, a paragraph after the first heading reports, and a
      paragraph below local text in a headingless entry reports.
- [x] 2.2 Have `ethos adopt create` write `# Agent Entry` and the declared paragraph, reading the
      entry document's name from `[root] agent_entry_document`. Done when a formed repository
      reports no `agents-entry` gap.

## 3. Compliance

- [x] 3.1 Make ETHOS's own `AGENTS.md` carry the declared paragraph, keeping its local sentences.
      Done when ETHOS reports no `agents-entry` gap and Prettier accepts the file.
- [x] 3.2 Add the regression cases: a missing paragraph, a paragraph after the first heading, a
      paragraph below local text in a headingless entry, an empty entry, a CRLF entry, a byte-order
      mark, a rewrapped paragraph, ETHOS's own entry, and a formed repository. Done when each case
      fails on its own defect and the passing cases report no gap.
- [x] 3.3 Record the change in the release notes. Done when `CHANGELOG.md` names it under
      `[Unreleased]`; the release cut moves it into its dated section.

## Workflow follow-up

- Each governed repository prepends the declared paragraph in its own Change, guided by the
  reported gap. This Change makes the gap visible; it does not edit another repository.
