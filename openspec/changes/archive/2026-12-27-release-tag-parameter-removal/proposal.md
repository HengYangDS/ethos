# Proposal

## Why

D-248 (owner, 2026-12-26 21:16, 「1 照此办」): `promote_release` still accepts a `tag` parameter
that names the release tag, although the tag is derived from the committed version and the
command surface stopped accepting `--tag` on 2026-12-07. The accepted requirement "Release tags
preserve native product version authority" says the release request SHALL NOT name the tag; the
parameter is the last way a caller can name one.

## What Changes

- `promote_release` (`src/ethos/adapters/mutation/accepted/release.py`) loses its `tag`
  parameter; the tag is always derived from the committed version through `release_tag_name`.
  `_selection_tag` takes no supplied tag.
- The two tests that pass `tag=` to `promote_release` stop passing it; the derived name `v1.2.3`
  is what they already assert.
- No tag-name template is added (D-248). The naming rule stays `v` followed by the committed
  version, owned by `release_tag_name`.
- No requirement changes: the spec already says the release request SHALL NOT name the tag, and
  its scenario already refuses the removed option. `skip_specs: true` applies.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

- `src/ethos/adapters/mutation/accepted/release.py`.
- `tests/unit/cli/land/test_release.py`.
- No CLI, configuration, documentation or behavior change: the CLI refuses `--tag` as
  `command_usage_invalid:land` today and the preview's next action already carries no `--tag`.
