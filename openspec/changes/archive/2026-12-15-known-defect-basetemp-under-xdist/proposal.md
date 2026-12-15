# Proposal

## Why

A pytest session whose `--basetemp` lies inside the checkout loses its whole run to an
`INTERNALERROR` about a crashed worker, and the sentence that explains the refusal never reaches the
person: the session-scoped guard in `tests/conftest.py` calls `pytest.exit` inside every worker,
which ends that worker rather than the session. The parallelism experiment of 2026-12-15 met it
three times before the guard was found, and no entry under `defects/` says so.

## What Changes

- One entry is added under `defects/` in the YAML front matter form,
  `basetemp-inside-the-checkout-kills-xdist-workers`. It states what a person sees, where the guard
  sits, what was reproduced, and the workaround.
- Its `since` is `v0.2.0-beta.7`: the guard came in `e46958af3`, and `git tag --contains e46958af3`
  begins at that tag.

Not breaking: the gates already place their temporary root outside the lane, so no gate reads this
path.

Out of scope: the repair. Moving the refusal to a controller-side hook, or making a worker's refusal
readable instead of fatal, changes when a session's first check runs and how a refused session ends;
that is a Change of its own.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes, so the Change sets `skip_specs`.

## Impact

- `defects/`: one entry added.
- `CHANGELOG.md`: one line under Unreleased, Changed.
