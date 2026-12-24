## Why

ETHOS 0.2.0 can judge a history rebuild and cannot carry one out. Three repositories wait for it.
The first, data-department-work-guidelines, has landed the record that authorizes its rebuild.

The older signature repair changes authors and signatures and moves every ref to one value. It
cannot rewrite a file, a message span or a tag off the accepted line. One of its modes, the repair
of the accepted tip alone, has no recorded use in the 20 governed repositories.

## What Changes

- `ethos lane repair-signature --rebuild <record> --apply` rewrites the declared history locally.
  It signs the new commits and tags, proves the result, and moves every declared ref in one
  transaction.
- `--rebuild <record> --rollback` undoes it with the inverse of that transaction.
- The originals stay in an owner-only side repository in the Git common directory.
- Every reader of a repair also reads a completed rebuild, without the key.
- **BREAKING**: `ethos lane repair-signature` without `--corrections`, and its option
  `--replacement`, are gone. A correction `{"<commit>": {"resign": true}}` re-signs one commit.

Publication into the re-created forge projects is the next Change. No release ships this one
alone.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `command-plane`: the repair command gains the rebuild's apply and rollback and loses the repair
  of the tip alone.
- `repository-governance`: how a rebuild is applied, proved, verified and undone, and where its
  originals live.

## Impact

- `src/ethos/adapters/repo/commit/`, `src/ethos/adapters/mutation/accepted/`,
  `src/ethos/adapters/admission/ref_move_policy.py`, `src/ethos/adapters/repo/hook/protocol.py`,
  `src/ethos/adapters/repo/git_effect_observation.py` and
  `src/ethos/contracts/operations/lane_repair.py`.
- A decision record that refines DR-0024.
- `docs/reference/command-plane.md` and `docs/reference/commands.md`.
