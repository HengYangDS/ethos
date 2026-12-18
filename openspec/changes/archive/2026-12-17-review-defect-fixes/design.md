# Design: repairing the confirmed review findings

## Context

See proposal.md — Why. Each fix is the smallest change that removes the wrong result; the
decisions below record the choice made where a second fix was possible.

## Goals / Non-Goals

- Goal: close the five confirmed defects without new rules or a widened gap vocabulary beyond one
  code.
- Non-Goal: the remaining review items (foundations 1, 4, 5; lanes 4–6; ocr mediums) — they are
  registered for after the freeze, not fixed here.
- Non-Goal: changing the Windows behaviour of the holder identity; see decision 6.

## Decisions

1. **A store refusal during retirement names the registered gap, not the SQLite message.**
   `retirement_failure` reads `isinstance(error, sqlite3.Error)` before the generic
   `outcome_of`, returns `lease_store_unavailable:<branch>` with
   `store_unavailable_diagnostic(error)` (the sqlite condition name, never the message or the
   database path) and no `stderr`, and both `except` tuples gain `sqlite3.Error`. The
   alternative — letting `outcome_of` carry `str(error)` as the gap, as a busy store did before
   it escaped — prints the database path and names no registered code.
2. **Two tag targets are refused at the request boundary.** The publication effect derives one
   source object: branches source `current_head`, a tag sources the annotated tag at
   `target_refs[0]`. `publication_request_gaps` now refuses `sum(ref.startswith("refs/tags/")) > 1`
   with `publication_target_ref_multiple` (registered under `contracts`, beside
   `publication_target_ref_duplicate`). Multiple `refs/heads/` refs stay admitted because every
   branch sources the same commit; a mixed set of kinds is already refused by
   `publication_target_ref_kind_mismatch` when the remote is observed. The alternative —
   refusing any second ref — breaks the registered proposal publication that pushes `dev` and
   `main` together.
3. **The hook closure asks about each dependency path.** Line 197 of `hook/admission.py`
   selected `f"{head}:{path}" if name in incumbent else f":{path}"`; the question is whether
   `path` is in the committed tree, so it becomes `path in incumbent`. A committed policy file
   whose newly staged `extend` target exists only in the index then reads `:path` and passes;
   before, it read a missing `HEAD:path` and refused with
   `pre_commit_native_policy_unavailable:path`. The function's decision density is unchanged.
4. **A combined outcome keeps only the matching part's next action.** `Outcome.combine` dropped
   its fallback tuple `(part.next_action for part in parts)`, which returned a passing or
   unknown part's action when the part carrying the combined verdict had none. The existing test
   that asserted the fallback now asserts the empty action; no caller passes `next_action` into
   `combine` in production today, so no continuation changes.
5. **Environment names fold only on Windows.** `run_command` folds key names with `str.casefold`
   when `os.name == "nt"` and leaves them exact elsewhere (`fold = str.casefold if os.name == "nt"
else str`). Windows environment names are case-insensitive; POSIX ones are not, and on POSIX
   the old fold removed `git_x` for a `GIT_` prefix and `pythonhome` for `PYTHONHOME`. The
   existing parametrised test passes exact-case names on POSIX; a new regression pins that a
   differently-cased key survives on POSIX and still folds under a monkeypatched `os.name == "nt"`.
6. **The Windows anchor refusal is recorded, not changed.** ocr high #50 read
   `application/caller.py` as refusing every MCP call on a platform without a process table.
   DR-0038 (owner words 2026-11-25) removed Windows support: the accepted distribution
   specification lists macOS arm64, Linux arm64 and Linux x64, and `require_supported_host`
   refuses any other system before a caller is read. On the supported platforms the process
   table reads. A failed read stays `ANCHOR_UNREADABLE`, which two existing tests pin as the
   declared-basis rule (`HolderIdentity(unavailable=True)` is not a declared identity). No code
   changes.

## Risks / Trade-offs

- A busy state store during retirement now reports `lease_store_unavailable:<branch>` instead of a
  traceback. The report's `stderr` key is absent for a store error, so a consumer that printed
  `stderr` must read `diagnostics` for the sqlite condition. Mitigation: the diagnostic carries
  the sqlite condition name, and the existing lease reports already use the same shape.
- Refusing two tag targets is a new refusal on a path that previously succeeded silently; any
  caller that published two tags in one invocation now gets `publication_target_ref_multiple` and
  must publish one tag per invocation. Mitigation: no registered flow publishes two tags at once,
  and two branch refs stay admitted.
- Folding environment names only on Windows changes the POSIX behaviour for a `remove_env` or
  `remove_env_prefixes` entry whose case differs from the actual variable. Mitigation: callers
  pass the exact names of the variables they name (`PYTHONPATH`, `NODE_OPTIONS`, `GIT_`, `MISE_`);
  a POSIX caller relying on the old fold must correct its name.
- Dropping the `combine` fallback means a combined blocked outcome with no matching next action
  now carries an empty action. Mitigation: no production caller passes `next_action` into
  `combine`, and the report consumers treat an empty action as none.
