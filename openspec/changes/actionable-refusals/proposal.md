# Proposal

## Why

Two refusals name their subject and not what a reader must know to act. Both were met on
2026-12-11 by one session proving the Change `proof-gap-explanations` in its lane, on head
`411dd1a10112`, and neither is repaired by that Change.

- A proof refused for `gate_failed:local-install-smoke` carries, in `diagnostics`, the gate's
  `exit_code` and `duration_seconds` and nothing it printed. That run's only cause,
  `hook_runtime_interpreter_source_unavailable` with the interpreter it refused, sat in that
  check's `stderr` in the artifact: `Python 3.14.11` from Homebrew's framework build, which
  `python_environment._admitted_python_image_source` refuses by design. The session read the gate
  as a cache or supply fault and reran the proof twice before it opened the artifact. The
  requirement `command-plane` already states that a bounded result keeps each failing step's
  first 20 output lines. `prove` never reaches it: `summarize_checks` drops `stdout` and `stderr`
  before the payload budget runs, so `bound.failing` is empty on every proof. The rule exists;
  the field that carries it is empty.
- A `lane retire abandon` receipt binds the external Git index by its full `stat` identity, the
  inode, modification and change times included. One read-only `git status` rewrites the index's
  stat cache, so `--apply` refused with `retirement_content_drift` although the index's content
  was unchanged and the worktree was clean. The session re-derived the receipt and read this as
  its own mistake. What the index holds is staged content; the process that holds that file open
  is observed live, by `observe_open_files`, in the same admission. Binding the cache makes the
  receipt depend on a reader having run nothing since the review.

## What Changes

- A proof result states, for each gate it executed that did not pass, the gate's own identifying
  output: the short lines its command wrote that name the cause, bounded, beside the exit status
  it already carries. `summarize_checks` keeps them for a check that did not pass; a passing
  check keeps none. The result budget's existing failing-step excerpt reads the same field, so
  the two agree. A proof whose gates ran and then refused for a quality obligation or a source
  change carries the same excerpts, so the refusal names the cause as well.
- An abandonment receipt binds the external Git index by the content it holds: the staged
  listing of every path's mode, object id and stage number, read as `git ls-files --stage`. It
  stops binding the index file's inode, size, times and byte digest, which Git rewrites without a
  change to that listing. A process that holds the index file open still blocks deletion, from
  the live observation that already runs; an index whose staged content changed still refuses.
- A regression for each: a failed gate whose cause is only on `stderr` names it in the result,
  inline, under the default budget; and an abandonment whose index only had its stat cache
  rewritten applies, while one whose staged content changed refuses.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `command-plane`: a proof result carries each executed failing gate's identifying output.
- `repository-governance`: a reviewed-content receipt binds the index's staged content, not its
  file identity.

## Impact

`src/ethos/application/proof/report.py`, `src/ethos/result.py` (the reader of the same field),
`src/ethos/application/proof/operation.py` and the proof adapters that refuse after the gates
ran, `src/ethos/adapters/mutation/lane_retirement/content.py`, and their unit tests.

- `CHANGELOG.md`: two entries under Unreleased → Fixed. A result gains
bounded output under a failing check and keeps the same size for a passing one. A receipt derived by this build
records the staged listing as `reviewed_content.index.staged_sha256`; a receipt derived by an
earlier build keeps the identity and file digest it recorded and verifies exactly as it does
today, so no stored receipt is rewritten or becomes unreadable. No public command changes form.
