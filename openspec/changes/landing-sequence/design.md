# Design

## Context

See [proposal.md](proposal.md) for why the landing sequence is proposed. The six gaps were read
again on dev `41006de94` on 2026-12-17 and still hold. Nothing here is decided yet: the rows are
sized and decided at the cut after 0.2.0, because DR-0040 freezes the laws an adopter meets
inside 0.2.0 and DR-0029's freeze admits no new refusal before it.

## Goals / Non-Goals

**Goals:**

- One record of the six gaps, each with what ETHOS owns today and what the relay's scripts add.
- A design that decides each gap before any code Change takes it.

**Non-Goals:**

- No product code, no test, no specification delta in this Change.
- The proxy session's scripts stay the executor; this Change does not ask it to stop.

## Decisions

- **Proposal only until the cut after 0.2.0.** The candidates stand in the proposal; the design
  decisions arrive with the tasks below. Alternatives: deciding now would put a law change inside
  the frozen beta's content (DR-0040).
- **The admission job is reporting, not a refusal.** A named job as the verdict and the
  unacquired-only rerun read runs ETHOS already reads (DR-0035); a later design that needs a
  refusal puts one question to the owner with R14 read first.

## Risks / Trade-offs

- [The relay's reading goes stale as the product moves] → Re-read each gap against the current
  dev before the design task is ticked.
- [The six gaps overlap other drafts (`guest-pipeline-admission` owns the ticket's hold,
  `release-copies-run` and `forge-command` touch the forge reads)] → The design task names, for
  each gap, the owning Change and what this row adds around it.
