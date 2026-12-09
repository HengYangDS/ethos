# Proposal

## Why

The supply image's manifest covers `.config/mise/mise.lock` among its inputs, so moving the Python
build to 20261201 made the bound image stale and the `ci-projection` gate refused the head. Every
dependent gate refused with it.

## What Changes

- The binding names the image rebuilt from the archived head `4cdf46e1d`, digest
  `sha256:9ff2165bc22dbe6cb0a9dc8aa96fd79c564e05d7ea66dea5fc03d81a3e1b7368`, published by
  dispatch run 48309118836 on `proposal/20261209-align-python-build-20261201`.
- The GitLab projection is re-rendered from the same declaration by the repository's own command.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None, so `skip_specs: true` applies.

## Impact

`.config/ci/pipeline.cue`, its `.gitlab-ci.yml` projection, and this Change's own record.
