# Tasks

## 1. Release entry

- [x] 1.1 Add the sentence under the 0.2.0 entry's Changed, naming the thirteen lifecycle commands
      and stating no compatibility promise in 0.2.0, with `next_action` as the supported way to
      continue. (CHANGELOG.md, written 2026-12-30.)
- [x] 1.2 Mark the same commands in the generated command reference by its source, the catalog's
      `lane` group help, and regenerate `docs/reference/commands.md` with
      `python -m ethos.surface.cli.reference`. (Written 2026-12-30; the rendering test
      `tests/unit/cli/test_command_reference_rendering.py` passes, 9 cases.)

## Workflow follow-up

Archive and full proof are run by the landing workflow, not ticked here.
