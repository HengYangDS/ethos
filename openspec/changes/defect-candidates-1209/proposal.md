# Proposal

## Why

Since 2026-11-27, sessions and governed repositories have reported defects that have no entry under
`defects/`. Read against the source of `dev` 1b38ef741 on 2026-12-09, fifteen of them still hold.
The paradigm also names a Keep a Changelog version in a comment, which the owner decided on
2026-12-02 that ETHOS's text should not do.

## What Changes

- Fifteen entries are added under `defects/` in the YAML front matter form:
  `archive-change-validation-refusal-names-no-issue`,
  `closeout-diverged-release-mirror-names-own-apply`,
  `empty-git-directory-refuses-lane-retirement`, `hook-install-reports-superseded-rollback`,
  `interrupted-proof-reports-interpreter-error-as-gap`,
  `lane-repair-paradigm-preview-passes-a-refused-apply`,
  `lane-start-holder-help-shows-two-segments`, `markdown-list-fix-deletes-lone-bracket-line`,
  `markdown-list-fix-joins-block-to-paragraph`, `merged-branch-only-lane-has-no-retirement`,
  `mise-fallback-backend-refusal-names-trust`,
  `push-refused-by-required-check-names-the-same-probe`, `readiness-tier-runs-at-full-cpu-width`,
  `shipped-gates-noted-as-legacy-provider-names` and
  `skills-gate-required-by-starter-rule-never-composed`.
- The comment on the changelog grammar in `src/ethos/contracts/paradigm/paradigm.toml` names Keep a
  Changelog without a version.

Not breaking: no command, gate or test reads `defects/`, and the paradigm change is a comment.

Out of scope: repairing any of the fifteen defects; changing the form of an entry.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes, so the Change sets `skip_specs`.

## Impact

- `defects/`: fifteen entries added, 99 in all.
- `src/ethos/contracts/paradigm/paradigm.toml`: one comment line.
- `CHANGELOG.md`: one line under Changed.
