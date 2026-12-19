---
title: "An archived Change outranks live active Changes and hides the ambiguity"
state: "open"
since: "v0.2.0-alpha.5"
workaround: >-
  Name the intended live Change in the environment: exporting `ETHOS_CHANGE=ethos-github-pin`
  made the same commit pass in the report (bdc6d7d8).
---

On a work lane whose tree holds several active Changes, `git commit` without `ETHOS_CHANGE`
raised the pre-commit hook (`ethos.adapters.repo.hook.protocol pre-commit`, which runs the same
scope decision as `ethos lane prewrite`). It reported material scope `archive_attested` with
`changes: [{"name": "keep-github-alone"}]` — an archived Change — and seven
`openspec_material_path_uncovered:<path>` gaps naming the paths being committed. It did not report
`openspec_active_change_ambiguous`, which `ethos status` reports for the same tree. Reported by
影片项目 (`local_154db1bc`) at 2026-12-16 16:29:11; their lane held four active Changes
(`decide-before-heavy-work`, `ethos-github-pin`, `faster-films-less-by-hand`,
`let-narration-converge`) and the seven committed paths were `.config/mise/config.toml`,
`.config/mise/mise.lock`, `CHANGELOG.md`, `openspec/changes/ethos-github-pin/.openspec.yaml`,
`openspec/changes/ethos-github-pin/design.md`, `openspec/changes/ethos-github-pin/proposal.md`
and `openspec/changes/ethos-github-pin/tasks.md`. Exporting `ETHOS_CHANGE=ethos-github-pin` made
the same commit pass (`bdc6d7d8`). None of this was re-run here; the entry reports the peer's run.

## Second reproduction

At 2026-12-16 17:11 on the same lane, same seven paths and same four active Changes, with
OpenSpec 2.3.0 on 0.2.0-beta.15 (source `9eab17bf2367`), two entries were compared and the peer
found the editor root to be the only input difference:

- Bare CLI prewrite, no `--editor-root`: gaps `["editor_root_missing",` the ambiguity gap naming
  the four Changes (the full value is under Raw fields), `material_scope.state = "not_available"`,
  `changes = []`, `uncovered_paths = []` — the honest answer.
- The hook's entry, which carries the editor root: `material_scope.state = "archive_attested"`,
  `changes = ["keep-github-alone"]`, all seven paths `openspec_material_path_uncovered`, and no
  ambiguity gap.

## Raw fields

`/Users/yheng/projects/filmkit/build/evidence/ethos-github-pin/hook-json-no-change.json` and its
`.note.md` beside it hold the bare CLI run (the hook's own JSON was not kept). The five files
there moved with the lane's retirement on 2026-12-16 17:48 under receipt `75c60041…`; the peer's
SHA-256 comparison of the move was not re-verified here. From `hook-json-no-change.json`:

- `required_gaps`: `["editor_root_missing",` and the ambiguity gap, whose value is:

```text
openspec_active_change_ambiguous:decide-before-heavy-work,ethos-github-pin,faster-films-less-by-hand,let-narration-converge
```

- `user_decision_required`: true; `next_action`: `openspec list --json`
- `data.material_scope`: `verdict` block, `state` `not_available`, `changes` `[]`,
  `uncovered_paths` `[]`, `required_gaps` `[the ambiguity gap]`

## The mechanism, read in the source (2026-12-17, head `4f99bfbfb`)

An archived Change outranks live active Changes. In
`src/ethos/adapters/admission/current/resolution.py`:

- `:360-363` defines `archive_closeout`: the official report passes, or blocks with nothing but
  "no active Change" gaps. `:365` computes `archived` with three triggers, one of them
  `archive_closeout`; `:429` keeps it only when `archive_closeout` holds.
- With it open, `:472-476` forces `official["verdict"] = "pass"` and empties its gaps, `:94-147`
  makes the archived Change's `authorized_paths` the whole authorized set, and `:516-520` returns
  `verdict="pass"` whatever the nested scope reports. `changes` then names the archived Change,
  every other path becomes `openspec_material_path_uncovered:<path>`, `state` reads
  `archive_attested`, and `next_action` tells the writer to create a new Change.
- `:443` is the only place `openspec_active_change_ambiguous` is raised, and only when
  `official_verdict != "pass" and archived is None`. A passing report never reaches it.

What makes the official report pass in the reported shape is in
`src/ethos/adapters/openspec/governance.py`: when `current_change is None` the selection gap is
added only if `archive_scope is None` (`:283-287`), and `lifecycle_payload` then becomes the
archive scope (`:289-296`). When the HEAD commit is an archive closeout, the ambiguity among the
listed active Changes is not carried into the official report.

A passing report also disagrees with its own material scope: `:94-147` reports `verdict: "block"`
with one `openspec_material_path_uncovered:<path>` per uncovered path, while the resolution the
archived branch returns is `pass`. The prewrite entry keeps a commit blocked only by re-reading
the nested `material_scope.get("required_gaps")` at
`src/ethos/adapters/admission/prewrite_decision.py:120`; a consumer that reads
`resolution.verdict` alone would admit what the nested scope blocks.

## Why it is a defect

- A live active Change should outrank an archived one. Here the archived one wins whenever the
  official report passes, and the writer is told to create a fifth Change instead of being told
  that its four do not cover these paths.
- The write still blocked in this instance (`openspec_material_path_uncovered` kept it blocked),
  so no unauthorized write happened. What is lost is the diagnosis: an agent told "create a new
  Change" will create a fifth Change over a repository that already has four that were never asked
  to cover the path.
- Tests cover the two behaviors apart and never together: `test_resolution.py:273-362` pairs
  ambiguity with new-Change bootstraps only; `test_prewrite_public_authority.py:290-321` pins
  `archive_attested` as a passing case over a stubbed resolution. The regression test added with
  this entry combines an ambiguous official surface with an archived transition.

## Unproved

- Whether the same shadowing reaches `ethos lane land` or `ethos prove`; only the pre-commit hook
  and the `ethos lane prewrite` CLI were observed, and neither of the two product entries was run
  over that tree. `application/proof/operation.py:381-384` gates the proof on `resolution.verdict`
  and `:412` takes `resolution.scope.paths`, so a proof that reached the archived branch with
  uncovered paths could be admitted; no run exercised it.
- Whether the fix belongs in the trigger order at `:365`, the ambiguity check at `:443`, or the gap
  suppression in `governance.py:283-296`; deciding it needs a Change of its own.
- The peer named the editor root as the only entry difference; the hook also judges the staged
  tree (`staged_tree_scope`, `staged=True`) where the bare CLI run judges the working files, and
  which difference opens the archived branch was not isolated here.

Found 2026-12-17.
