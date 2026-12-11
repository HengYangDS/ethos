# Tasks

## 1. Pages

- [x] 1.1 Move the adoption and recovery sections verbatim to `adoption-contract.md` and
      `recovery-contract.md`, and rewrap all three pages at 100 columns. Done when the block
      comparison shows every block of the old page exactly once in the new pages and nothing else
      added but the new pages' front matter, titles, purpose and see-also lines, and the umbrella's
      sentence naming them. Done: `a8aa1d0b7`; all 104 blocks carried once, nine added.
- [x] 1.2 Name the two pages from the umbrella and list them in `docs/governance/README.md`. Done
      when `markdown-links` and `docs-registry` pass. Done: `a8aa1d0b7`; both pass.

## 2. Readers

- [x] 2.1 Point the context reader's `adoption` and `recovery` sources at the new pages, add the
      pages to the wheel and sdist lists and to the paradigm's required documents. Done when
      `tests/unit/repository/test_context.py` shows each section named for those roles is a heading
      of its page and the page is linked from the umbrella, and
      `tests/unit/contracts/test_repository_paradigm.py` passes. Done: `a8aa1d0b7`; both files pass.
- [x] 2.2 Point the eight links to a moved section at its new page, and the comment in
      `system/surfaces.toml`. Done when no file outside `openspec/changes/archive/` links a moved
      anchor on the umbrella and `markdown-links` passes. Done: `a8aa1d0b7`.
- [x] 2.3 Run `openspec validate design-contract-pages --strict` and the documentation, audit,
      design-integrity and packaging gates on the lane head. Done when each passes. Done:
      `a8aa1d0b7`; the Change validates, twelve gates pass and the packaging tests pass.

## 3. Review

- [x] 3.1 Get one independent review of the whole Change and answer each finding in code or in the
      design. Done when the design's Review Record lists every finding with its answer. Done: seven
      findings, each answered in the Review Record.

## Workflow follow-up

- Prove the archived head with a full proof before landing.
