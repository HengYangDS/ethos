# Design

## Context

`src/ethos/adapters/mutation/publication/observation.py` is the one owner of live peer reads, as the
requirement "Remote publication observations preserve epistemic state" says. Each request runs one
`git ls-remote` within `timeout.git_seconds` and keeps a failure's command, cwd and exit or timeout
state. `src/ethos/adapters/mutation/publication/execution.py` calls it before every peer's effect
and after the peer's push; an unavailable read before the push ends `preflight_unknown`, and one
after the push ends `outcome_unknown` with the remaining peers pending. See proposal.md - Why for
the failures that this design answers.

The facts read on 2026-12-08: the repository whose runs failed reads its peer over SSH; its
publication payloads of that day record exit 128 for the failed reads, each one read; a hand read of
the same ref took 0.3 seconds and succeeded. Which side closed the connection was not established,
and the design does not depend on it.

## Goals / Non-Goals

**Goals:**

- A peer that refuses a read for a few seconds does not end a publication unknown.
- The observer's bound stays one declared value; no new parameter.
- A failure still says exactly what was run and now how many times.

**Non-Goals:**

- Telling a refused connection from a missing repository or a denied key: Git exits 128 for all of
  them, and the observer keeps no stderr.
- Reading a peer through another path when Git cannot.

## Decisions

**Read again only on a non-zero exit.** A timeout has used the whole bound; a read that cannot start
fails the same way every time; a malformed or ambiguous advertisement is a fact about the peer, not
a transient. A non-zero exit is the only failure that a later read can turn into an observation.

**Up to three more reads, after 2, 4 and 8 seconds, inside the Git bound.** The pauses are a module
constant in the observer, not a declared parameter: they shape how one bounded observation is made,
and the bound that a repository may declare, `timeout.git_seconds`, still limits the whole
observation. Each further read takes the time left before the deadline as its own timeout, and a
pause that would reach the deadline is not taken. A peer that refuses every read therefore costs at
most 14 seconds of pauses more than today for each peer read, never more than the bound; a
publication reads each peer before its push and after it.

**The bound ends no later than the enclosing command scope.** Several gates run in a command
scope with a deadline, and every command inside it already gets no more time than the scope has
left; a pause does not run a command, so the observer reads the scope's deadline
(`process.command_deadline`) and takes the earlier of it and its own bound. Every read, the first
included, gets the time left. Which gates reach a peer read was not traced; the rule holds for
any caller.

**A further read that times out keeps the refusal before it.** That read had only the rest of the
bound, so its timeout says that the bound ended, not why the peer failed; the failure keeps the last
non-zero exit and counts every read. A timeout is therefore reported only for a first read, which
had the whole bound that `timeout_seconds` names. After a pause the time left is read again, and no
read starts when none is left. The 2026-11-26 report
published at a third run 35 seconds after the second; the doubling pauses reach 14 seconds within
the default bound of 30, and a longer series would need a larger bound, which a repository may
declare.

**The observer owns the repetition.** Every caller of a peer read (the publication's reads before
and after its push, proposal absorption, rebuild listings and the push check) goes through this
observer, so one change covers them and no caller repeats a read itself. The reachability probe in
the Git adapter is not a publication read and keeps its single read.

**A push is never repeated.** The publication's effect is an exact compare-and-swap; when the read
after it stays unavailable, the outcome stays unknown and the next run's read before its effect
decides whether the peer already holds the commit (`already_applied`).

Surveyed before building: no installed tool or Skill offers a bounded re-read for a Git command, and
Git has no option to retry `ls-remote`; the product's other repetition, the compare-and-swap retry
of the attestation set, repeats a write under a lease and does not fit a read.

**A failure counts the reads it asked for and names the declared bound.** `reads` counts every
read the observer started, including one that the process layer refuses at once because the
enclosing scope has already ended (it raises a timeout before any process starts), and
`timeout_seconds` is the declared `timeout.git_seconds`, not the shorter time that a tighter
scope left. Reporting the effective bound and skipping a read that has no time would need a
second failure shape for a case no publication path reaches today; the scope that set the
deadline knows its own share.

## Risks / Trade-offs

- [A peer that is down holds each publication up to 14 seconds longer before it ends unknown] → the
  pauses are bounded by the declared Git bound.
- [Whether 14 seconds covers the refusals seen is not measured; the cause of the exits was not
  established] → a failure now states its number of reads, so the next report shows whether the
  series was too short.
- [A read that succeeds after a refusal leaves no record] → only a failure states its reads, so how
  often a later read rescues a publication stays unmeasured.
- [Inside a scope tighter than the Git bound, a failure names the declared bound, and a read that
  the expired scope refused counts] → the record does not tell these apart; the decision above
  states it, and the scope's owner reads its own deadline.
- [A test that makes a peer fail would wait the pauses] → the suite's process fixture replaces the
  pause with none, so tests read again without waiting; the observer's own tests check the pauses.

## Migration Plan

None. The change ships in the next release; the known defect entry names it.
