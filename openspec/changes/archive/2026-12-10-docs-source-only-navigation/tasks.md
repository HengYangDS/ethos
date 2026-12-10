## 1. Repair

- [x] 1.1 Label the four links on `docs/reference/command-plane.md` with the `source-only` title and text that says `source`, so each still resolves to its owner in a source checkout.
- [x] 1.2 Run `tests/unit/repository/test_context.py::test_installed_navigation_preserves_required_links_without_source_checkout` and see it pass.
- [x] 1.3 Run `openspec validate docs-source-only-navigation` and see it pass.

## 2. Proof

- [x] 2.1 Prove the lane head with `ethos prove --execute --full --json` and see `verdict` `pass`.
