## Context

`ethos status` composes `workspace_status_observation`, `workspace_status_validation`, the current
resolution, the hook runtime and commit policy. The repository paradigm is evaluated one layer
away, by `repository_paradigm_report`, reached today through `domain/status.py:audit_for_root`,
which only `lanes land`, `closeout` and proof call. So the conformance verdict has no observation
point in the command agents read first, and `ethos status` reports a pass while a paradigm
obligation is unmet.

Measured on ETHOS's own tree at `feed8b37c`, `repository_paradigm_report` costs 2.53 s cold, of
which `code_size_gaps` is 2.46 s: it tokenizes each of 1,147 tracked Python files to count
effective lines. `ethos status` itself costs 1.2 s. Wiring the report in unchanged would triple
the command's cost.

## Goals / Non-Goals

Goals: the status payload carries the paradigm report and its required gaps block there; no tree
that passes the paradigm changes its verdict and no gap changes class; `status` stays a fast read.

Non-goals: an enforcement point in each governed repository's CI, dating the reporting obligations,
and the terminal-state declaration. No obligation is armed by this Change.

## Measured

Read 2026-12-11 in this Work Lane; each figure is one cold process on the named tree.

- `repository_paradigm_report` on ETHOS's checkout: 2.53 s before the short-circuit, 1.55 s after.
  `code_size_gaps` alone: 2.46 s before, 1.18 s after (98 of 1,147 Python files are above 500
  physical lines and are the only ones measured).
- `ethos status` on this Work Lane (3,805 tracked files), in one process with and without the
  report: 1.11 s without, 2.70 s with, so the paradigm adds 1.59 s. On ETHOS's checkout: 0.98 s
  to 2.73 s, 1.75 s added.
- The short-circuit reports the same gap set as the full measure on both trees: 0 gaps each.
- Thirty governed working copies (15 repositories and their candidate copies) all report
  `verdict=pass` and `required=0`; only reported gaps exist, at most di-effect's 356 and dmgr's
  197. So this Change alters no governed repository's verdict today.

## Decisions

**`status` evaluates the paradigm only where a profile is valid.** A directory with no
`.ethos/profile.toml` is not a governed repository: `repository_paradigm_report` would report its
eight missing root carriers as required gaps, so an ungoverned checkout would start blocking.
`load_repository_profile(root).state` is the existing owner of that fact; no new declaration. A
directory that declares a valid profile but is not a Git checkout is governed: it claims the
paradigm, so its missing carriers are required gaps like any other. Such a directory already blocks
`status` today on `git_repository_missing` and inactive write admission.

**The report joins the payload as its own outcome part.** `inspect_status` already reduces
`owned` and `unowned` outcomes; a third part `Outcome.of(report_verdict(report),
*required_gaps)` keeps the paradigm's own verdict rather than re-deriving it from gap strings.
Reported gaps enter `data.paradigm.reported_gaps` only, so they cannot reach `required_gaps`,
`verdict` or `next_action` — the boundary `repository-paradigm` already declares.

**The code ceiling decides from physical lines first.** Effective lines are the physical lines
that bear a code token, so they can never exceed the physical line count: a file whose physical
lines are at or below the ceiling cannot exceed it, and measuring it is wasted work. Only a file
above that count is measured. Measured on ETHOS's tree, 98 of 1,147 Python files are above 500
physical lines, and the report falls from 2.53 s to 1.55 s (cold, ETHOS's tree).

**A source the measure cannot read or parse stays a gap at any size.** The short-circuit keeps the
syntax check for Python files below the ceiling, so the gap set is exactly what it was: a 20-line
file that does not parse is still reported. Dropping that check would cut a further 0.6 s but would
stop reporting a file that cannot be measured at all, a real defect. This is the trade the
measurement supports: about 1.5 s instead of 2.5 s, with no change to any verdict.

**The check refuses exactly what the count refuses.** Below the ceiling only the check runs, so a
source that the count refuses and the check accepts would pass or fail by its size. The count used
to blank each standalone string in the text and tokenize the result, which broke the indentation
of a statement that followed the string on its line: valid Python such as `"doc"; b = 2` after an
indented block raised `IndentationError` (independent review of `b0a735de6..27add0225`, F4). The
count now tokenizes the source as it is and leaves the strings out by their position in the tree.
Over ETHOS's 1,153 Python files the effective lines and the layout-invariant tokens are unchanged;
only that class of file is now measured instead of refused. Under DR-0029 this is a ruled defect
fix that removes a false gap; it adds none. A test holds every declared measure to the rule.

**The paradigm's repair is the next step only when nothing before it has its own.** A pending
closeout comes first, since the candidate may carry the repair. A Work Lane whose resolution blocks
with a step of its own, such as choosing among active Changes, keeps that step: the repair applies
through prewrite, which needs the very selection, and it is no decision for a person (independent
review, F1). A blocking resolution with no step leaves the repair named.

## Risks / Trade-offs

- Added latency → measured in one process, `status` rises by 1.59 s in this Work Lane (3,805
  tracked files) and 1.75 s in ETHOS's checkout, against a `status` of about 1.1 s. A repository
  with fewer tracked files pays proportionally less. A later Change may cache the measure by blob
  identity; this one does not.
- A derived lock in starter evolution → a repository formed with this release's starter records
  `uv.lock` among its starter outputs, so evolution merges the lock as text with the repository's
  own; one formed before the starter wrote a lock keeps its own and gets no template lock
  (independent review, F2). Either way the lock describes the manifest before the patch, so a
  patch that changes the manifest reports `uv lock` as the action after it, and the preview's
  next step names it. Regenerating the lock inside the plan would need the merged tree checked out
  and a resolver run in the preview; this Change does not.
- Two evaluations of one fact → `audit_for_root` keeps its own call for proof, land and closeout.
  They read different roots, and one Change should not widen into both owners.
- A dirty worktree → the paradigm reads the worktree copy of a tracked file, as `lane prewrite`
  does; the report names the file.
- Commit cost → the installed hooks execute `ethos.adapters.repo.hook.protocol`, which never calls
  `status`, so a commit pays nothing of this added cost.
- Payload budget → `status` is bounded at 16 KiB. A repository with many reported gaps (dmgr 197,
  di-effect 356) exceeds it, so `bound.partial` names `paradigm` and the inline entry keeps only
  its scalar fields: the verdict and the next action. Both gap lists stay in the digest-bound
  detail artifact. Required gaps go too when the top-level list is what crosses the budget: the
  inline payload keeps at least half of them and reports `bound.required_gaps_total` and
  `bound.omitted_gaps`, so the count is never lost, and the artifact holds every one.
