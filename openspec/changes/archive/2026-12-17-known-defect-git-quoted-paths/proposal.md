# Proposal

## Why

On a Work Lane whose diff touches a path with a non-ASCII name, `ethos prove` reports
`changed_paths_invalid` and closes without a proof: `committed_change_paths` reads
`git diff --name-only` without `-z`, the Git environment ETHOS gives it keeps `core.quotePath` at
its default, and so Git C-quotes the name with backslashes, which `_valid_path` refuses. Two
`git status --porcelain` reads beside it have the same shape. Session `local_1d80476a` reported it
on 2026-12-17 against 0.2.0-beta.15, and no entry under `defects/` says so.

## What Changes

- One entry is added under `defects/` in the YAML front matter form,
  `git-quoted-path-refused-as-changed-paths-invalid`. It states what a person sees, where the reads
  and the check sit, what the reporting session said and what was verified in the source, and the
  workaround.
- Its `since` is `v0.2.0-alpha.5`: the reads, the Git environment and the check came in
  `180a8150b`, `d2c0dfe1a`, `c27970b49`, `01312f13d`, `a4d07a89c`, `5330cd69c` and `e21a2561d`, and
  `git tag --contains` on each begins at that tag.
- One line is added to `CHANGELOG.md` under Unreleased, Changed.

Not breaking: no command, gate, test or shipped file reads `defects/`.

Out of scope: the repair — `-z` on the `git diff --name-only` read and both `git status --porcelain`
reads, with `_dirty_entries` reading NUL-delimited records (rename pairs included). It changes what
the change scope and the dirty provenance read, so it needs a Change of its own.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes, so the Change sets `skip_specs`.

## Impact

- `defects/`: one entry added.
- `CHANGELOG.md`: one line under Unreleased, Changed.
