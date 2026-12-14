## 1. The generated reference

- [ ] 1.1 Add `ethos.surface.cli.reference` with `render()` and a module entry that writes the page.
  Done when running it writes `docs/reference/commands.md` and a second run leaves it
  byte-identical.
- [ ] 1.2 Mark the page `linguist-generated` in `.gitattributes`, and have the docs registry's
  length ceiling skip a registered page that the bound `.gitattributes` marks, as
  `worktree_received_paths` reads it, in the gate and in the governance audit, with `.gitattributes`
  in the docs-registry input statement. Done when
  `source-format`, `markdown-lint`, `prose` and `docs-registry` pass with the page present, and the
  generated-page cases in `test_markdown_length.py` and `test_docs_health.py` fail without the skip.
- [ ] 1.3 Add `tests/architecture/test_command_reference.py`, comparing the committed page with a
  rendering in a fresh interpreter and naming the command that writes it. Done when it passes, and
  fails after one line of the committed page is changed.

## 2. Documentation

- [ ] 2.1 Link the page from `docs/reference/README.md`, and from `docs/reference/command-plane.md`
  with the `source-only` title. Done when `markdown-links` and `docs-registry` pass.
- [ ] 2.2 Write the construction principle in "Construction And Evolution Discipline" of
  `docs/governance/product-design-contract.md`. Done when the docs gates pass.
- [ ] 2.3 Repair the three wording items: "The four below" in `docs/guides/README.md`, the taxonomy
  sentence in `docs/README.md`, and the `docs/concepts/` sample path in
  `tests/architecture/test_repository_hygiene.py`. Done when each names what is there and the docs
  gates and that test pass.
- [ ] 2.4 Add the changelog line under `[Unreleased]`. Done when `CHANGELOG.md` holds it.
