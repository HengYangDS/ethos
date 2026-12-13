# Tasks

## 1. Check

- [ ] 1.1 Read the wheel table in one place. Done when `ethos.repository.release.resources` maps the
      shipped set below `ethos/resources/` from `packages` and `force-include`, and `carried_paths`
      reads `force-include` through the same reader.
- [ ] 1.2 Report installed-navigation gaps in the Docs Registry report. Done when a shipped page with a
      relative link whose target is not shipped yields
      `installed_navigation_unresolved:<page> -> <href>`, and a `source-only` link whose text does not
      name its source yields `installed_navigation_unlabelled:<page> -> <href>`, both in
      `required_gaps`.
- [ ] 1.3 Keep the boundaries. Done when a `source-only` link that names its source and a repository
      that ships nothing below the resource root both report no such gap.
- [ ] 1.4 Retire the duplicate. Done when the navigation test in `tests/unit/repository/test_context.py`
      is removed and its staging helper still serves the policy-bytes test.
- [ ] 1.5 Name the check where its declarations live. Done when the `docs-registry` gate in
      `system/gates.toml` lists `installed-navigation` and requires `pyproject.toml`, and
      `docs/governance/docs-registry.md` and `system/README.md` each say in one sentence that the gate
      reports it.

## 2. Verify

- [ ] 2.1 Add the regression cases in `tests/unit/governance/test_docs_installed_navigation.py`. Done
      when a shipped missing link and an unlabelled `source-only` link fail the report, and the
      labelled, external and no-declaration cases do not.
- [ ] 2.2 Run the checks before the archive: the repository formatter, `openspec validate --all
      --strict`, the fast docs gates, and the tests of the docs registry, the test selector and the
      packaged resources. Done when each passes on the committed head.

## Workflow follow-up

- One independent review of the whole change before its archive, then the full proof on the archived
  head. Landing waits on the owner's word, as for C10 (D-119) and C7 (D-122).
