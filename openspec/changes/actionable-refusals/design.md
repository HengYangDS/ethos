# Design

## Context

Two refusals name their subject and not the fact a reader needs. Each is a boundary where the
product knows the fact and drops it before a result or a receipt is written.

A proof's gates run in `run_plan_checks` (`application/proof/operation.py`). Each check carries
`stdout`, `stderr`, `diagnostics`, its exit status and timings. `summarize_checks`
(`application/proof/report.py`) projects that check into `data.checks`, keeping eleven fields of
which none is output. The result budget (`result.py`) already has a failing-step excerpt,
`bound.failing`, that keeps a failing step's first 20 output lines. Its source is
`result.data["checks"]`, so the empty projection is what makes the excerpt empty. When the proof
accepts its gates and refuses later, for a quality obligation or a source change, it writes the
same normalized checks to the artifact and raises, so the same projection decides what that
result carries.

A `lane retire abandon` review writes a `_ReviewedContent` (`contracts/retirement.py`): the
worktree root's node, the external index's path and node, and a manifest that holds every literal
node of the worktree, keyed by digest. `_snapshot` (`lane_retirement/content.py`) records each
node's identity as eight `stat` fields: `st_dev`, `st_ino`, `st_mode`, `st_uid`, `st_size`,
`st_mtime_ns`, `st_ctime_ns` and `st_nlink`. Verification re-observes each node and requires an
exact match, so any write between review and removal refuses. That is right for a reviewed
worktree file, whose content the review names. It is wrong for the index: Git rewrites that file
whenever a command refreshes its stat cache, content unchanged.

Measured 2026-12-11 in a scratch repository with one linked worktree (record and figures under
`build/evidence/actionable-refusals-20261211/index-binding-measurement.md` in the notes
repository): `git status` rewrote the index file on every run, with a new inode each time;
its byte digest changed on the first two steps and stayed put on the third; its staged listing,
read as `git ls-files --stage -z`, was identical at every step. So binding the inode, the times
or the file's bytes all leave the receipt depending on what a reader did after the review.

The same listing can be read from the index's own directory with or without its worktree:
`git --git-dir <index's parent> ls-files --stage -z` lists the same entries after the worktree
was removed, and it leaves the index file's bytes unchanged.

## Survey

`tool-survey` was run for this capability on 2026-12-11. Deployed skills that match by name or
description cover provenance indexes, changelog extraction, CI diagnosis, code review, evidence
auditing and general Git workflow; the skills market returned no match; the agent CLIs listed are
unrelated (image, video, notes, mock servers). None governs how this product projects a failed
check into a bounded result or what a lane receipt binds, so both halves are built here.

## Goals / Non-Goals

Goals:

- A reader of a blocked proof learns, from the result, why an executed gate did not pass.
- A receipt still refuses a change to what it reviewed, and still refuses a process that holds
  the worktree or the index open.
- Every existing receipt keeps verifying as it does today, and no stored receipt is rewritten.

Non-Goals:

- Redacting gate output. That is `gate-output-redaction`, which owns masking values a gate
  prints.
- Binding other local Git state, such as the attributes or exclude files; that is
  `local-git-state-binding`.
- A change to any command's form, or to the artifact's own record, which keeps every stream whole.

## Decisions

### 1. A failed gate's excerpt lives on its check, one rule for both readers

The summary keeps, for a check whose verdict is not `pass`, a bounded excerpt of what its
command wrote, its stderr's lines before its stdout's, under `failure_output`:
`{"stream", "lines", "omitted_lines"}`, where `stream` names the streams it drew on. The kept lines are the first ones, each capped, and the
whole excerpt capped, exactly as the budget's native failure excerpt already reads a failure. A
passing check keeps no such field, so a green proof's result is byte-for-byte what it was.

`result.py`'s `_inline_step` reads that field when the check carries one, so `bound.failing`
keeps the same lines instead of an empty excerpt. The two readers share one shape and one cap;
they cannot disagree on what a cause looks like.

Why the first lines and not the last: every excerpt this product already publishes is
prefix-first, the requirement that governs `bound` names the first 20 lines, and the observed
gates put the reason in the prefix. The failure that motivated this Change printed
`nox > Session install_smoke raised exception OutcomeError('hook_runtime_interpreter_source_unavailable')`
on its first stderr line. Tail-first would have been a second rule with no measured advantage.

Alternative rejected: keeping the output under `data` beside the gate reference and trusting the
budget to shrink it. The default budget is 16 KiB and a proof's `data` holds scope, artifact
reference and footprint; one gate's traceback would move its entry into a side payload, which is
the hiding this Change removes.

Alternative rejected: a new `data.gate_failures` list. It duplicates `data.checks`, which already
names each gate and its verdict.

### 2. The receipt binds the index's staged listing

`_staged_rows(index)` reads `git --git-dir <index's parent> ls-files --stage -z` under the
observation environment and returns that listing; `_staged_sha256(rows)` digests it. The
receipt's index node becomes
`{"kind": "file", "staged_sha256": "<64 hex>"}`: no identity, no file digest. Any staged path, its
mode, its blob, its stage number or a new or removed entry changes the digest; a rewritten stat
cache does not.

The count of entries is not stored beside the digest. The digest already covers it, and a second
field that a check must keep agreeing with is a second source, not a summary of the first.

Removal re-checks the index before unlinking each reviewed node. That loop keeps its guarantee at
the cost of one admission per node: each admission stats the index through its directory, refuses
another owner or kind, and compares the four-field stamp. While that stamp is unchanged the
listing is not read again; a changed stamp re-reads it and compares the digest. The guarantee
rests on Git writing its index by rename, so a moved file carries a new stamp; an in-place write
that kept inode, size and modification time would not be seen. Each guard reads the listing once,
then again only when the stamp moves.

Process holding stays a separate, live observation. `admit_reviewed_content` runs
`observe_open_files`, which reports the `(st_dev, st_ino)` of every file an inspected process
holds, and `verify_reviewed_content` refuses `retirement_content_in_use` when a held identity is
one of the nodes it verified — the nodes' *current* identities, read at verification time. A
process that holds the index open still blocks removal.

Alternatives rejected:

- Keeping the file's `sha256` and dropping only its identity. Measured: a plain `git status`
  changed the file's bytes too, so this refuses exactly as the identity did.
- Keeping the identity's inode alone. A rewrite may also move the inode, and a rule carved out of
  three of eight fields reads as an accident rather than a contract.
- Dropping the index from the receipt. The accepted scenario says the observer scopes its search
  to the worktree and the external index, and staged, uncommitted content lives in the index; a
  receipt that ignored it would authorize removing a worktree out from under staged work.
- Reading the listing through the worktree (`git -C <worktree> ls-files`). It fails once the
  worktree is removed, which is exactly when recovery verifies the index again.

### 3. A receipt written by an earlier build keeps the binding it recorded

The node's own shape decides the rule. A node with `staged_sha256` is verified against the staged
listing; a node with `identity` and `sha256` is compared exactly as it is today. So a receipt
derived before this Change behaves as it did — it can still refuse for a stat-cache rewrite — and
no stored receipt becomes unreadable or needs rewriting. A receipt derived by this build can no
longer refuse for one.

A reviewed content recorded before this design carries `identity`; the union node keeps every one
of them readable and compared exactly as before.

This is a shrink in what a new receipt binds, in the safe direction: it admits a receipt whose
stat cache moved and never admits a listing that differs.

## Risks / Trade-offs

- A gate that writes an enormous traceback is still read into memory before it is capped. The cap
  applies to what is kept, not what is read; the existing excerpt has the same property.
- `bound.failing` and `data.checks` now carry the same lines for a proof over budget. They are
  the same capped bytes from one source, and the excerpt is what the budget's ordering protects,
  so the repetition is accepted rather than teaching the budget to consult a second shape.
- A receipt derived by this build no longer proves the index file was the same file. It proves
  the staged content was the same, which is what the review is about; the file's owner and kind
  are still checked at every admission.
- Each admission now opens the index's directory chain to check its owner and kind, so a removal
  pays one directory walk per node rather than one `lstat`.

## Risks / Trade-offs (continued)

A receipt this build writes is not readable by an earlier build: its index node carries no
identity, which the earlier contract requires. A receipt is derived and applied by one build in
one continuation, so the downgrade this would require is not a path the product takes; the refusal
an earlier build gives is a validation error, not a silent acceptance.

A read of the staged listing that fails refuses `retirement_content_drift`. The index can no
longer be shown to stage what was reviewed, and a fresh review is the safe remedy; the sibling
reader of untracked content reports `retirement_content_observation_unavailable` for its own
read, which a removal does not treat as drift.

## Migration Plan

None. No stored receipt is rewritten; a receipt from an earlier build keeps the binding it
recorded. A receipt is derived and applied by one build in one continuation in the normal case.

## Open Questions

None.
