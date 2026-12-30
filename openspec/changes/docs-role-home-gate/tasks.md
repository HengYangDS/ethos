# Tasks

## 1. The role-home obligation

- [x] 1.1 Report a governed page whose first-level directory below the docs root is not the home
      of its declared role, with the page, the role and the expected home, and verify the documents
      test shows a how-to page outside `guides` as a reported gap
- [x] 1.2 Leave an attached role, a role with no declared home, and a page that the declaration
      names by its path uncompared, and verify the documents test shows an index page, an evidence
      page outside `research`, a conforming page and a named-path page as expected
- [x] 1.3 Declare the obligation in the paradigm's reporting list and update the `[documents]`
      comment that says no gate reads the table yet, and verify `ethos status --json` passes while
      naming a violating page under its reported gaps

## 2. Documentation

- [x] 2.1 State the check in the docs registry's role-home passage in place of the sentence that
      no gate reads the table yet, and verify its attached-role, named-path and taxonomy-role
      sentences still read as one contract
- [x] 2.2 Validate the Change with `openspec validate docs-role-home-gate --strict` and verify no
      warning remains

## Workflow follow-up

- Prove the exact head through the host's queue and land it through the candidate and accepted
  path.
- Publish the landed accepted and release branches to both peers.
- Archive the Change after acceptance, moving any durable ruling to its owner.
