# Tasks

## 1. The rule reads the marks

- [x] 1.1 `src/ethos/adapters/repo/git_attributes.py` exposes the bound reading the length rule
      needs: `bound_documents` returns the tracked page list and the marks in one read. Done when a
      unit test shows a committed mark, a mark in `.git/info/attributes` and a mark on a page
      outside the documentation root answering differently.
- [x] 1.2 `current_document_length_gaps` takes the received paths and skips only a registered page
      in that set, keeping the symbol-link and UTF-8 refusals and every other check. Done when the
      same page with and without a mark is reported differently and an unreadable page still says
      `docs_source_unavailable`.

## 2. Every reader answers from one read

- [x] 2.1 `docs_registry_report`, `audit_for_root` and `ethos status` pass the tracked list and
      the marks from `bound_documents`. Done when the docs-registry report and the governance audit
      judge the same page list and marks for one tree, so their length verdicts agree.
- [x] 2.2 `src/ethos/contracts/gate-inputs.toml` names `.gitattributes` and `*/.gitattributes` for
      the registry, prose, Markdown-lint and configuration providers, and `pyproject.toml` for the
      schemas provider. Done when a test asserts both carriers for each of the four providers.

## 3. The requirement states it

- [x] 3.1 The `quality` delta adds the scenario 「A generated page exceeds the ceiling」 to the
      requirement 「Current Markdown stays within one navigable topic」. Done when
      `openspec validate --strict` passes for this Change.

## 4. Gates, review and archive

- [x] 4.1 The lane's architecture gates and the affected test files pass on the committed head.
- [x] 4.2 One independent review of the whole Change; its findings are answered in code or here.
      Evidence: reviews `7157f41fa..5f8652bc5` (9 comments), `5f8652bc5..b664f9e37` (6 comments),
      `b664f9e37..b6f267090` (2 comments) and `222309784..7c736f28e` (0 comments), each triaged;
      the first answered in `4e3a9eca8`, the second in `7a6305047`, the third in D3's contract
      sentence and the refusal test, and the fourth in `7c736f28e`.

## Workflow follow-up

Everything below belongs after this archive, so no checkbox holds it: the archived head is the one
proven and landed, and the landing head is named in the reply.

- The full precheck passed on the pre-archive tree `ebe685be` (7748 passed, 1 skipped in 1922.26s,
  0 findings, 2026-12-16 06:38:39) and the review chain covers through `7c736f28e`. This commit
  changes `tasks.md`, so the precheck runs again on the tree the archive takes, and
  `ethos lane archive-change` archives the Change.
- An incremental precheck on the archived tree (`PRECHECK_SINCE` naming the passed pre-archive
  precheck), then the full proof in one host ticket (`ethos host run --wait 14400`, START and DONE
  lines to the keeper) at the archived head.
- `ethos land` moves `candidate/dev`, the closeout moves `dev`, `mise run bootstrap` and
  `ethos hook install` rebind the accepted root, and `ethos status` reads clean; the lane retires
  after that.
- The generated page's Change (`work/20261213-docs-reference-projection`, at `40fb63be6`) is
  refreshed onto the new `dev`, proved at its archived head and landed under the runtime that now
  carries this rule. No forge publication (D-156).
