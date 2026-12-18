# Repair the review findings that a verification held on dev

## Why

A read-only verification of the 2026-12-17 full-repository review, run on 2026-12-19 against `dev`
at `70ea91da5`, held seven findings that were left unfixed when the earlier repair lane closed.
The readers of the pipeline-proof Change found two more, in the paradigm's reading of a CI step.
Each is a wrong result on a reachable path, and none adds a refusal, so each is a defect fix or a
narrowing that the 0.2.0 freeze admits (DR-0029):

- Recovery commands that ETHOS renders for an agent to run write `--root <path>` by string
  formatting. A root that holds a space or another shell-special character renders a command that
  splits the path into several arguments, and the next-step classifier reads it as prose.
- `ethos host status` marks a ticket `holding` by counting the tickets it could read, so a later
  ticket shows `holding` when an earlier live ticket's record is unreadable, although admission
  counts the earlier ticket and keeps the later one waiting.
- A lane write's recovery reads the process table again instead of reusing the identity that
  decided its gaps, so the gaps and the step they name can come from two different readings.
- A `lane lease rebind --apply` whose store write is refused still reports the Lease it observed
  before the write, so a refused report states a Lease it did not confirm.
- An architecture test asserts that at least one active Change exists, so it fails on a checkout
  whose Changes are all archived, although the rule it checks is about any `tasks.md` of a Change.
- A persisted publication request reports its size by reading the file again, where the bytes it
  wrote are already in hand.
- Four sites repeat the decoding that `ethos.adapters.process.stream_text` owns.
- The paradigm reads a CI step as a shell program, a required `inline-shell` gap, when a separator
  sits inside a parameter expansion (`echo ${NAME:-a;b}`) or a GitHub `run: |` block opens with an
  empty line; the shell runs one command in both.

## What Changes

- Every rendered command that names a root builds it with `shlex.join`, as the rest of the product
  already does; a root of safe characters renders the same text as before.
- `HostQueue.entries` takes each ticket's state from its position among the held locks, so the
  listing agrees with admission.
- `CurrentAuthority` keeps the observed holder identity and passes it to the recovery step; its
  `identity_basis` is derived from that one reading.
- A rebind report names a Lease only when its verdict passes.
- The format-selection test classifies a representative Change `tasks.md` path instead of the
  checkout's active Changes.
- The publication request reports `len(payload)`.
- The four decoding copies call `stream_text`.
- `inline_shell` strips the text it reads and does not count a separator inside an open parameter
  expansion. A command substitution keeps its separators, so only these two shapes stop being
  read as programs.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Each fix brings the code back to behavior that the accepted specifications already require;
no requirement changes.

## Impact

Command rendering in remediation, landing, closeout, abandonment and hook admission; host
admission's listing; current authority; the Lease rebind report; the publication request receipt;
three decoding sites and one tool; the paradigm's CI step reading. No interface, gap code or schema
changes.

Out of scope until after the 0.2.0 tag, because each would add a refusal: the format path match,
the gate schema bounds, the script digest, a proof's check of its base after its slot is admitted,
the issue-data rewind check, the wheel manifest read, and the five other misreadings of a CI step,
each of which would turn a step now read as one command into a program.
