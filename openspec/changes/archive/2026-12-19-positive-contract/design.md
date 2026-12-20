# Design

## Context

The shared agent rules already require positive contracts, and the proposal's measurement shows that
a rule nobody reads at the moment of writing does not hold. ETHOS has two carriers that reach every
governed repository without that repository doing anything: the guidance that `ethos status`
reports, whose `product-meaning` source is the product design contract, and the repository paradigm
report, which `status`, `audit`, the paradigm gate of a proof and `pre-commit` read. A new paradigm
obligation enters as reporting (`repository-paradigm`, "A new obligation enters as reporting"), so
it changes no verdict during the 0.2.0 freeze (DR-0029, DR-0035).

## Goals / Non-Goals

**Goals:**

- One statement of the principle, covering code, tests, specifications, documents, configuration,
  deletions and migrations, that every agent reads through `ethos status`.
- One obligation that finds the reverse patch in tests in the languages governed repositories test
  in, Python, JavaScript and Go, and names the positive restatement.
- ETHOS reports none of its own.

**Non-Goals:**

- Arming the obligation. It leaves the reporting list in a later release, after ETHOS and the
  governed repositories read it and repair what it reports.
- Finding reverse patches in prose, specifications or configuration. The principle governs them;
  a form for them joins later as a declared form over that carrier class, through the same
  obligation.
- Editing another governed repository. Each repository restates its own tests once it selects the
  release that carries this Change.

## Decisions

### The owner is the repository paradigm

The obligation `positive-contract` is a paradigm obligation, declared reporting. Considered:

| Approach                                 | Reaches every repository    | Changes a verdict now | Reason                                                                                                                                                     |
| ---------------------------------------- | --------------------------- | --------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Paradigm obligation, reporting (chosen)  | yes, through its report     | no                    | The paradigm already owns shared obligations with a reporting state and a repair per gap.                                                                  |
| A gate in `system/gates.toml`            | yes, through proof          | yes                   | A gate has no reporting state; a failing row is a new rule under the freeze, and it would read the same carriers again.                                    |
| The principle alone                      | yes, through guidance       | no                    | The shared rules already said this and the measured cases accumulated anyway.                                                                              |
| An external analyzer (ast-grep, Semgrep) | only after supply admission | no, if made a report  | Its rules match syntax inside one file; the criterion below compares a value with every other tracked file, so ETHOS would own the criterion all the same. |

### The criterion: the old name stays only in the history

No deployed Skill, library Skill, agent CLI or installed tool on the host detects this (a survey of
2026-12-19), and Ruff, ESLint and `go vet` have no rule for it.

A test file has a gap when one of its negated assertions names a quoted value that no other line
of that file holds and no tracked file outside the tests and the history holds. The first condition
leaves out a value that the test itself creates and then checks for, such as a fixture path. The
second leaves out a value that the product still states, so a check of current behavior is not a
gap. What remains is a value that exists only to be denied: a retired name, file, key or version.
The criterion needs no exception list: a refusal or security boundary written as a positive
contract declares its refused inputs in the product, so its test names them through that
declaration and reports nothing.

Test files are named by each language's own convention, so the paradigm prescribes no test
organization: pytest's default `test_*.py` and `*_test.py`, Go's `*_test.go`, and JavaScript's
`*.test.*` and `*.spec.*`. The history is the effective record roots, the retained roots, the
changelog and the decision records, each already declared.

### Negation forms are declared per language

Each code language row of the paradigm declares its test-file patterns and its negation forms: a
regular expression whose `{string}` placeholder stands for one quoted literal or a concatenation of
literals, which the module joins into the value. Measured forms only: Python `assert <value> not
in`, `assert not hasattr(<object>, <value>)`, `assertNotIn(<value>` and an absent path built with
`/ <value>`; JavaScript `.not.toContain(<value>` and its siblings and
`assert.ok(!<expression>.includes(<value>))`; Go `if strings.Contains(<text>, <value>) {` and
`NotContains(t, <text>, <value>`. A form for another language or carrier is one more declared row.

### One gap per test file

The carrier is the test file, so a gap's identity holds while lines move. The repair names each
line and value and the restatement: assert the complete accepted set by equality and delete the
denial, or, for a boundary, declare the refused inputs in the product and assert over that set
with the reason it is a boundary.

### The principle lives in the product design contract

One paragraph in Construction And Evolution Discipline. The guidance routes "Build or revise a
capability" to `product-meaning`, so an agent in any governed repository reads it before it writes.
The obligation's repair text cites it rather than restating it.

### The guidance names where a reported gap and its repair are read

Status lists a reporting obligation's gaps in `data.paradigm.reported_gaps`, and only by identifier;
`ethos lane repair-paradigm` previews each gap with its repair, the line and the denied value
included. The guidance's status step read only the required gaps, so an agent never met a reported
one. One sentence in that step names both, and so serves every reporting obligation, not this one
alone.

### ETHOS restates its own tests

Each test the obligation reports in ETHOS is restated: an existing positive contract that already
covers the retired value lets the denial go; otherwise the test asserts the complete set. ETHOS's
report then names no `positive-contract` gap.

A retired phrase of an accepted specification is not asserted absent in its place. An accepted
specification changes only through a Change's reviewed delta, so the phrase stays in the history,
and the test asserts what the requirement holds.

## Risks / Trade-offs

- A value built outside the test file, by a fixture module or an f-string, reads as a gap. The gap
  is reported and blocks nothing; a false gap is acceptable where a false pass is not.
- A reverse patch written in another form (a set difference, `== False`, a regular expression)
  is not found. The principle carries it, and a measured form joins as a declared row.
- The obligation reads every tracked text file once per report. Its cost is measured on ETHOS
  before the proof and must stay small beside the report's current cost.
