# Proposal: the starter's lock names its interpreter

## Why

`adopt --create --starter python-library` blocks with `formation_starter_generation_failed`
on a host where no interpreter satisfies the starter's declared Python floor and automatic
downloads are disabled. Both forges' `host-conformance` jobs failed this way on `dev`
`6abe2b33f` (GitLab job 99299, GitHub job 150664258678), and the cause is the product's own
acceptance environment: it runs the installed CLI with a fresh `HOME` and a `PATH` holding
only `git` and `ssh-keygen`. There `uv lock --offline --no-python-downloads` reports
`No interpreter found for Python >=3.12 in managed installations or search path` and
formation stops before a plan exists.

## What Changes

- The starter's lock step names the interpreter that runs the product
  (`uv lock --python <sys.executable>`), as the generator already names its floor with
  `uv init --python 3.12`. The formed project keeps its declared `requires-python`; the lock
  resolves with the product's own runtime instead of searching the host.
- A regression test composes the python-library starter with `HOME` and `PATH` stripped the
  way the acceptance strips them.
- One added requirement in `repository-governance` states that starter composition does not
  depend on ambient interpreter discovery.

Not breaking: a host that could already discover an interpreter keeps the same result.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: one added requirement, "Starter composition names its interpreter".

## Impact

`src/ethos/adapters/repo/starter/generation.py` and `tests/unit/adoption/test_python_starter.py`.
No CLI, schema or manifest change; the formed starter's declared floor and outputs stay as
they are.
