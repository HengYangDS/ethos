---
title: "A Git-quoted path in a lane diff is refused as changed_paths_invalid"
state: "open"
since: "v0.2.0-alpha.5"
workaround: >-
  Run the proof with `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.quotePath
  GIT_CONFIG_VALUE_0=false` in its environment; the reporting session reads this as closing the
  gap with nothing else changed.
---

On a Work Lane whose diff touches a path with a non-ASCII name, `ethos prove` reports the gap
`changed_paths_invalid` and closes without a proof. Reported 2026-12-17 by session `local_1d80476a`
against 0.2.0-beta.15 on a lane diff that deleted files with non-ASCII names; the source below was
read at `22693c19b` (v0.2.0-beta.16), and the refusal was not reproduced here.

`committed_change_paths` in `src/ethos/adapters/repo/dirty/change_provenance.py` runs
`git diff --name-only <base_ref>...HEAD` without `-z`, and `git_environment` in
`src/ethos/adapters/repo/git.py` sets `GIT_CONFIG_GLOBAL` to `os.devnull` with `GIT_CONFIG_NOSYSTEM`
set, so `core.quotePath` keeps its default of true. Git then writes each path with a non-ASCII byte
inside double quotes with C escapes, such as `"\303\251.txt"` for `é.txt`, and
`committed_change_paths` returns those lines as they are. `commitment_fact_gaps` in
`src/ethos/contracts/proof/plan.py` passes each entry of `changed_paths` to `_valid_path`, which
refuses a path that holds a backslash, and appends `changed_paths_invalid`.

The two `git status --porcelain` reads beside it have the same shape: `dirty_provenance` and
`working_content_changed` pass no `-z`, and `_porcelain_path` strips the surrounding double quotes
but keeps the escapes.

Workaround: run the proof with `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.quotePath
GIT_CONFIG_VALUE_0=false` in its environment (the reporting session's reading: the gap disappears
and nothing else changes). `git_environment` merges an inherited indexed `GIT_CONFIG_*` overlay
(`_git_config_overlay`), so the setting reaches `committed_change_paths`.

Found 2026-12-17.
