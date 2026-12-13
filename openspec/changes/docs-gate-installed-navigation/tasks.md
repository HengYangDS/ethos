# Tasks

## 1. Check

- [x] 1.1 Read the wheel table in one place. Done when `ethos.repository.release.resources` maps the
      shipped set below `ethos/resources/` from `packages` and `force-include`, and the test selector
      and the gate-input key read the table through it.
- [x] 1.2 Report installed-navigation gaps in the Docs Registry report. Done when a shipped page with a
      relative link whose target is not shipped yields
      `installed_navigation_unresolved:<page> -> <href>`, and a `source-only` link whose text does not
      name its source yields `installed_navigation_unlabelled:<page> -> <href>`, both in
      `required_gaps`.
- [x] 1.3 Keep the boundaries. Done when a `source-only` link that names its source and a repository
      that ships nothing below the resource root both report no such gap, and an unreadable manifest
      or page reports `installed_navigation_unknown:<path>` instead of raising.
- [x] 1.4 Retire the duplicate. Done when the navigation test in `tests/unit/repository/test_context.py`
      is removed and its staging helper still serves the policy-bytes tests.
- [x] 1.5 Name the check where its declarations live. Done when the `docs-registry` statement in
      `src/ethos/contracts/gate-inputs.toml` names `pyproject.toml`, the gate in `system/gates.toml`
      lists `installed-navigation`, and `docs/governance/docs-registry.md` and `system/README.md` each
      say in one sentence that the gate reports it.

## 2. Verify

- [x] 2.1 Add the regression cases in `tests/unit/governance/test_docs_installed_navigation.py` and
      `tests/unit/adapters/gates/test_input_key.py`. Done when a shipped missing link, an unlabelled
      `source-only` link and pages from a carried file, a carried directory and the package fail the
      report; the labelled, external, re-entering and no-declaration cases do not; and the provider,
      run as another build, opens no data file outside its statement (its own modules lie inside the
      root), while a statement without `pyproject.toml` fails the case.
- [x] 2.2 Run the checks before the archive: the repository formatter, `openspec validate --all
      --strict`, the fast docs gates, and the tests of the docs registry, the test selector, the gate
      inputs and the packaged resources. Done when each passes on the committed head.
- [x] 2.3 Record the defect this Change's proof met. Done when
      `defects/proof-slot-wait-misses-a-moved-candidate.md` states the shared candidate read, the
      observed stale run, the reproduction and the workaround, and the changelog names the entry; the
      repair belongs to the product line.

## Workflow follow-up

- One independent review of the whole change before its archive (done; its findings are answered in
  the code and in design D2 to D5), then the full proof on the archived head. Landing waits on the
  owner's word, as for the earlier documentation Changes.
