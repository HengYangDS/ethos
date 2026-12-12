# Tasks

## 1. Move, absorb, retire

- [ ] 1.1 Move `docs/concepts/kernel-model.md` to `docs/architecture/kernel-model.md` and correct
      every page that links it. Done when `docs/concepts/` no longer exists, the page keeps its
      subject, role, state and body, and no relative link names the old path.
- [ ] 1.2 Move `docs/_meta/README.md`'s two facts into `docs/README.md` and retire the page. Done
      when `_meta` holds only `taxonomy.toml`, the root states where the taxonomy and the document
      vocabularies come from, and the docs-registry gate passes.
- [ ] 1.3 Retire `docs/history/`. Done when both pages are gone, the plan, DR-0011 and
      provenance-and-attestation cite the exact Git origin
      `a74d01910e0ce01850ca1b2e224cf126230bb3a3:docs/history/docs-topology-contract-20260708.md`
      with the section each needs, and no page links a `history/` path.
- [ ] 1.4 Correct the declarations in one commit with the pages. Done when `paradigm.toml`'s
      `required` and `projections` name `docs/architecture/kernel-model.md` and no longer name
      either retired path, `pyproject.toml`'s package mapping and force-include list agree,
      `taxonomy.toml` holds no `[[retained]]` row for the retired original, and the three tests
      name the new path.

## 2. Guides

- [ ] 2.1 State the merge rule in `docs/guides/README.md`: two guide pages merge only when one
      reader does them as one task, in one sitting, with one result. Done when the index carries the
      rule and lists the four existing pages.

## 3. Verify

- [ ] 3.1 Run the checks before the archive: the repository formatter, `openspec validate --all
      --strict`, the docs gates (`docs-registry`, `markdown-links`, `markdown-lint`, `prose`), the
      installed-navigation test in `tests/unit/repository/test_context.py`, and the local-install
      smoke gate. Done when each passes on the committed head.

## Workflow follow-up

- One independent review of the whole change before its archive, then the full proof on the
  archived head. Landing waits on the owner's word, as for C10 (D-119).
