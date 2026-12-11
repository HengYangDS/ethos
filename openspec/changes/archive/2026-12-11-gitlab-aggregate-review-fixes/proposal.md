## Why

An independent review of `gitlab-aggregate-check` and `gitlab-aggregate-merge-requests`, after both
were archived, found five findings. Two are holes in the test that guards the aggregate: the rule
walk answered "runs" when no rule matched, and it treated every merge-request clause as running, so
removing the clause that keeps `ethos:commit-policy` in the default detached merge-request pipeline
left the test green. Three are statements in the archived records that contradict the deliverable or
the records' own corrections. The test is the only thing that makes the aggregate's promise checkable
before the forge sees it, so its holes are the serious ones.

## What Changes

- `tests/architecture/test_gitlab_aggregate.py` resolves rules as GitLab does: a list that matches
  nothing keeps the job out, and the two merge-request flavours — merged results and the default
  detached pipeline — resolve separately. A unit case pins the no-match rule.
- The archived records are corrected where they state the opposite of what ships:
  `gitlab-aggregate-check/proposal.md` calls the aggregate's script a bare `true` when it is the echo
  naming the three jobs; `gitlab-aggregate-check/design.md` says the branch-push pipeline is what a
  merge request is gated on, which its own correction contradicts; and
  `gitlab-aggregate-merge-requests/proposal.md` says the requirement's name changes with its text,
  when the title is its identity and stays.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The accepted requirement already covers both events; only the test and the archived records
change.

## Impact

- `tests/architecture/test_gitlab_aggregate.py`, and three archived OpenSpec records under
  `openspec/changes/archive/2026-12-11-gitlab-aggregate-*/`.
- No runtime code, no CUE source, no projection, no Forge setting, no proof gate.
- Out of scope: renaming the accepted requirement. A title is its identity, so the extension stays
  in the text and scenarios and the archived proposal now says so.
