# Repair the confirmed review findings before the 0.2.0 freeze

## Why

The full-repository review of 2026-12-17 (ponytail explorers and an open-code-review of the
range, evidence in `build/runtime/work/retrospective-20261217/`) confirmed five small defects in
`dev` at `f60902482`. Each is a wrong result on a reachable path, not a style concern, and each
was left to the pre-freeze window:

- A retirement that meets a busy or unreadable state store lets `sqlite3.Error` escape the
  `except` tuple of `apply_operation` and `execute_retirement_operation`, so the CLI fails with a
  traceback instead of the structured blocked report every other refusal produces.
- A publication that names two tag `--ref` values projects both tags onto the first tag's object
  (`target_refs[0]`), silently mis-pointing the second tag, because the request check refuses
  duplicates but not two tags.
- The pre-commit hook's native-policy closure picks the `HEAD:` or `:path` revision by asking
  whether the policy file itself is in `HEAD` instead of whether the dependency path is, so a
  staged extend chain whose policy file is committed fails with
  `pre_commit_native_policy_unavailable`.
- `Outcome.combine` falls back to a non-matching part's `next_action` when the part carrying the
  combined verdict has none, so a blocked result can carry the action of a part that passed.
- `run_command` removes environment keys by case-folded name on every platform, so on POSIX it
  strips a differently-cased variable (`pythonhome` for `PYTHONHOME`, `git_x` for `GIT_X`).

One further review item, ocr high #50 (the MCP server refuses every call when the process table
is unreadable), is not a defect: ETHOS supports macOS and Linux only (DR-0038, accepted
distribution spec), where the process table reads; the anchor refusal is the declared-basis rule
that existing tests pin.

## What Changes

- `retirement_failure` maps a `sqlite3.Error` to the registered `lease_store_unavailable:<branch>`
  gap and the store diagnostic, with no store message in the report; both `except` tuples gain
  `sqlite3.Error`.
- `publication_request_gaps` refuses more than one `refs/tags/` target with the new registered
  gap `publication_target_ref_multiple`; multiple branch refs stay admitted.
- The hook policy closure selects `HEAD:<path>` per path (`path in incumbent`), not per policy.
- `Outcome.combine` takes `next_action` only from a part whose verdict equals the combined one.
- `run_command` folds environment names only when `os.name == "nt"`.
- One regression per fix, and the two existing tests that pinned the old behaviour are updated.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes. The fixes keep the behaviour the accepted capabilities state.

## Impact

`src/ethos/adapters/mutation/lane_retirement/operation.py`,
`src/ethos/application/publication/request_gaps.py`,
`src/ethos/adapters/repo/hook/admission.py`,
`src/ethos/contracts/outcome.py`,
`src/ethos/adapters/process.py`,
`src/ethos/contracts/codes/gaps.toml`, and the tests that read them:
`tests/unit/lanes/retirement/test_operation.py`,
`tests/unit/cli/land/publication/test_admission.py`,
`tests/unit/adapters/repo/hook/test_admission.py`,
`tests/unit/kernel/test_outcome.py`,
`tests/unit/adapters/test_process.py`. One new gap code (`publication_target_ref_multiple`); no
wire change and no schema change.
