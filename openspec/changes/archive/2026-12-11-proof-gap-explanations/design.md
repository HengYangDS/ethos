# Design

## Context

See proposal.md - Why. Three observations on a real blocked head (`a7cbc52` in a governed book
repository) shape the approach, and each is measured rather than inferred:

- The proof's gap reads `quality_obligation_unproven:behavior`. The answer is the gate report's
  `unclaimed_paths`, two layers down inside the artifact JSON.
- The suggested next action, `ethos plan --changed --json`, returns `state: no_changes` with no
  gap on the same head. `ethos status --json` carries no `quality_subjects`, no `owner` and no
  `code_correctness_map`, so it cannot show the subjects either.
- A passing proof carries `scope`, `openspec_lifecycle`, `attestation` and `transition_plan`; a
  blocked one carries only `required_gaps`, `artifact_reference`, `proof_attestation_selected` and
  `footprint`.

The gap text is read whole by `operation._plan_next_action`, by the readiness run's tests and by
a governed repository's own tooling, so its wording is a compatibility surface.

## Goals / Non-Goals

**Goals:**

- A refused quality axis names the subjects its evidence did not claim, without the reader opening
  the artifact.
- The repair text that ships with the refusal says where that answer is and what to change.
- A blocked proof keeps the run-level context a passing one carries.

**Non-Goals:**

- How a repository declares its coverage sources. The measured repair for the observed gap is one
  entry in that repository's coverage `source`; this Change stops at naming it.
- Whether `--change` should narrow a proof's scope. It does not today, and the two measured runs
  differ in nothing that bears on this gap.
- Any change to the gap's own text or to the tooling that compares it whole.

## Decisions

### The gap name stays; the detail is added beside it

`quality_obligation_gaps` returns what it always returned, and `quality_obligation_detail` returns
the per-axis comparison the same walk already computes. One private `_quality_obligations` computes
both, so the two can never disagree. Changing the gap text to carry a path would break each reader
that compares it whole.

The detail carries counts beside two samples rather than four full lists, because the two failures
a reader must tell apart are opposite: evidence that claims too little (a subject the axis declares
and nothing measured) and evidence that claims something the policy never declared. It reports
`declared_subjects`, `observed_subjects`, `unclaimed_count` and `extra_count`, with example subjects
in `unclaimed` and in `extra`. The counts are the answer; the samples say what kind. A full list is
not the answer for a large repository — this one declares 516 behaviour subjects, and a list of that
size does not survive the result budget (below).

The sample is capped by characters, not by a count. A fixed count of five per axis was measured and
did not hold: two refused axes, five subjects each and paths of about seventy characters came to
1423 bytes, over the one-kilobyte inline limit, so `apply_payload_budget` moved the whole detail
into the side payload — the same hiding this Change removes. The sample now keeps leading subjects
until their combined length reaches 160 characters: measured at 483 to 611 bytes for two axes with
5, 50 and 600 subjects and path tails of 30 to 120 characters. One subject longer than the budget
is still kept, so the sample never comes back empty while a subject exists.

An axis whose expected list is invalid gets the gap and no detail: the declaration is the repair
then, and there is no observed set to compare it with.

### The detail enters `data`, and the next action names it

A proof refused for a quality obligation is raised in `issue_proof_attestation`, which has the
plan's policy and the normalized checks in hand; it is the one place where both the gap and the
comparison exist. It writes `data.quality_obligation_detail` into the error's observation, which
already carries `required_gaps` and the artifact reference.

The remediation table stays the owner of repair text. Its quality-obligation row now says to read
`data.quality_obligation_detail.<axis>.unclaimed`, make the evidence measure those subjects (for
behavior, the coverage source its test run declares), then rerun the proof. The proof assembly
names no repair of its own, so the two cannot drift. `_proof_next_action` keeps its original
fallback; a repair action built from `ethos status` was tried and withdrawn because the status
payload has no field that answers it.

The detail has to stay inline for that text to be true. `apply_payload_budget` keeps a `data` entry
of at most one kilobyte and moves a larger one into a side payload, so an unbounded detail would be
moved — measured: a first full-list version put the detail and `required_gaps` into a 680 KB side
file, and `data` no longer held the answer. The character-budget sample keeps every axis well under
that limit, and the counts need no sample at all.

### A blocked proof keeps the context a passing one has

A passing proof carries `openspec_lifecycle` and `changed_paths`; a blocked one carried neither,
so a reader could not tell whether the selected Change had any effect. Both are already computed
before the gates run, so the stop path adds them to the data it returns. The fields describe the
run, not the verdict, so they are the same shape in both.

## Risks / Trade-offs

- **A second value beside the gap can drift from it.** Avoided by computing both in one pass from
  one walk; the regression asserts the gap tuple and the detail for the same checks.
- **The detail enlarges every refused proof's data by one object per unproven axis.** Bounded: one
  entry per axis in `code_correctness_map`, and only for axes that failed. A passed axis adds
  nothing.
- **The remediation text names a `data` key that only exists on a refused proof.** It is reached
  only from a refused proof's gaps, so the reader who sees it holds that payload.
- **`changed_paths` on a blocked result is the resolved scope, not the executed set.** On a stop
  before the gates the two coincide; a reader must not take it as proof of what ran, and the
  `executed` field remains the one that reports that.
