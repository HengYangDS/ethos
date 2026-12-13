# Design

## Context

Nine governed repositories run ETHOS's full proof in CI through the common verification model
`.config/ci/verification.cue`, whose job runs
`mise exec --locked -- ethos prove --host --execute --full --json > <report>`. ETHOS runs its own
proof from source inside `nox -s hosted_verification`, whose argv is a constant of
`tools/ci/hosted_verification.py`. Five run no ETHOS proof:

| Repository              | CI                                                             | Generator                                                                         |
| ----------------------- | -------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| aigw-cli                | GitHub and GitLab; installs ETHOS and calls no `ethos` command | its own Go tool over its own CUE model                                            |
| architecture-publisher  | GitHub and GitLab; no `ethos` call                             | its own `projection.mjs` over its own CUE model                                   |
| openai-responses-proxy  | GitHub and GitLab; `ethos hook` only                           | its own `project.py` over its own CUE model                                       |
| web-ingestion-benchmark | GitHub and GitLab; no `ethos` call                             | ETHOS's projection declaration without the common model, and its own `project.py` |
| symphron                | none                                                           | none                                                                              |

The paradigm already reads pipeline files: `pipeline-model` reports a repository that writes its
pipelines by hand, and `ci_steps` in `orchestration.py` parses GitHub and GitLab steps for two
readers. A reporting obligation changes no verdict: `status`, `prove`, `land` and formation read
only required gaps, and pre-commit reads no pipeline. Under the freeze of DR-0029 and DR-0040 a
reporting rule enters as no new rule (DR-0035).

## Goals / Non-Goals

**Goals:**

- Every governed repository learns, from its own `status` and proof, each Forge where no job runs
  ETHOS's full proof, with a repair that names the common verification model.
- ETHOS declares once what counts as the full proof, and the common model's test holds the model
  and the reader together.
- A new repository holds the rule by declaring the common model and running `ethos lane project`.

**Non-Goals:**

- Arming the rule. What this reader does not read is listed under Risks as the conditions for
  arming; the release law dates the arming (D-104, step 3).
- A repair that writes a pipeline. The repair names the source; generation stays with
  `ethos lane project`.
- Changing ETHOS's own CI in this Change (see Decisions).

## Decisions

### One reporting obligation, one reader

`pipeline-proof` joins `reporting` in `paradigm.toml`. Its reader, `pipeline_proof_gaps`, runs
beside `pipeline_model_gaps` in `report.py`, so the same `status` and `prove` evaluate it in every
governed repository. Alternative: a gate of its own. Rejected: a gate runs only where a proof runs,
and the five that need the report run none.

### What counts, declared once

Under `[pipelines]`, one `proof` table names the command that counts: `ethos prove` or
`-m ethos.cli prove`, then `--execute` and `--full`, and no other argument than `--host` or
`--json`. That is the command the common model writes, which ends in a redirection of its report.
The shell passes the command the step's words less each redirection and its target, wherever they
stand, so `> report.json --gate lint` is a focused proof and `ethos 2>&1 prove ...` runs the full
proof. The table lists what is accepted, not
what is refused: a list of refused flags missed `--scope`, which the proof also treats as focused,
`--full=false`, and `--help`, which prints and exits with success; an accepted list needs no update
when the command gains an option.

A GitHub `run` step or a line of a GitLab job's `script` counts only when it is written plainly: one
line of plain words (ASCII letters, digits and `_./=-`) and redirections to plain targets, in which
a Forge expression that closes on its own line reads as part of a word, a line continuation joins
its lines and a comment may end the step. A quote, an escape, an expansion, an operator, a glob or
any other character makes the step no proof, and so does a redirection standing alone with no plain
word after it, which the shell refuses, or a word or target that is only an expression, which GitHub
may resolve to nothing so that the shell gives its place to the next word. The reader does not read
shell. Five rounds of review each found a text that the reader took one way and bash another,
from a quoted `${{` to a continuation between `$` and `(`, and each repair exposed the next. A
positive grammar removes the cause rather than the case: a step that bash could read in more than
one way is no proof, so the worst case is a false gap, which the job's owner closes by writing the
step plainly. Every proof step that holds in the fifteen repositories today is written so:
`mise exec --locked --` and `ethos prove --host --execute --full --json`, its report redirected to
`build/evidence/ci/verification.json` (read 2026-12-13). The paradigm's `inline-shell` reading stays
as it is: a step that it reads as a shell program, where `|| true` or a pipe could hide the proof's
result, is already a required gap.
A GitLab key that starts with `.` is a template, and a key that configures the whole pipeline
(`default`, `variables`, `workflow` and the rest) is no job; a job takes the `script` it inherits
through `extends` from the last parent that declares one, unless it writes its own
(architecture-publisher's `verify:*` jobs and web-ingestion-benchmark's `python 3.14` take theirs
from a template). A parent the file does not hold, such as one an `include:` file defines, ends the
search with no `script` read, so an earlier parent never stands in for it. `before_script` and
`after_script` do not count. `PipelineModel` gains the field, since it refuses unknown keys; each
invocation must be plain words split by one space, none of them a flag, and each flag a bare
`--name`, so a blank entry, `$ETHOS prove`, `ethos prove --full` or `--full=true` cannot load. What
a plain word is has one source, `PLAIN_WORD` in the declaration, which the reader also reads: a
declared invocation that the reader could never match does not load. The GitHub and GitLab step
readers and this reader parse a pipeline file through one function, which reads exactly one
document, as the step readers of the armed obligations did before: reading more there would change
their verdicts.

Alternative: run `gitlab-ci-local` (installed) to resolve the merged pipeline. Rejected for the
reader: the paradigm runs in-process in every governed repository's `status`, and a Node tool in
that path is a new supply for all of them. It is the reference for testing the arming conditions
later. `actionlint` answers no question about which job runs which command.

### Gaps and their places

One gap per Forge that has pipeline files and no counting job, carried by `.github/workflows/` or
`.gitlab-ci.yml`; a repository with no pipeline file has one gap on `.config/ci/`. The repair text
names the source, not a third copy of the command: run ETHOS's full proof in a job of this Forge's
pipeline, as `.config/ci/verification.cue` generates it through `ethos lane project`; with no
pipeline file, run CI on at least one Forge from that model. With one Forge no model is needed, as
the paradigm already allows. The model's path has one source, `COMMON_MODEL` in
`repository/policy/projections.py`: the projection compiler's two checks of a declared `common`
model held it as two literals on dev, and the repair reads the same constant.

### The common model is tested against the reader

`tests/unit/projection/test_verification_model.py` asserts that the model's rendered GitHub and
GitLab files report no `pipeline-proof` gap, so the model and the reader cannot drift apart. The
conforming fixture `tests/support/paradigm.py` gains one GitHub workflow that holds the proof, so
the tests that assert exact gap lists keep them.

### ETHOS reports its own two gaps until 0.2.0

ETHOS's proof runs behind a Nox session, which this reader does not follow, so ETHOS reports gaps
on `.github/workflows/` and `.gitlab-ci.yml` from the release that carries the reader. Options
compared:

|                                     | 1 Pass the proof argv to the session                                    | 2 Report until ETHOS conforms        | 3 Follow the task runner             | 4 Split the CI step                                            |
| ----------------------------------- | ----------------------------------------------------------------------- | ------------------------------------ | ------------------------------------ | -------------------------------------------------------------- |
| ETHOS's CI now                      | `pipeline.cue` at two sites, the session's usage, two regenerated files | unchanged                            | unchanged                            | a literal proof step, then a receipt step that runs on failure |
| What says what CI runs              | the model names the argv; the session keeps supply and receipt          | the model and the session's constant | the model and the session's constant | the model alone                                                |
| Reader                              | as designed                                                             | as designed                          | must read Python code                | as designed                                                    |
| Proves ETHOS's dev pushes on GitLab | no                                                                      | no                                   | no                                   | no, until its rules change                                     |

Option 2 is taken for beta.16. In the freeze, options 1 and 4 cost a CI change on two Forges and
host tickets in the window of the gate rows, and neither makes ETHOS's GitLab job prove a dev push.
Option 4 is the end state, since the model alone then says what CI runs, and it goes first after
0.2.0, before the rule is armed.

## Risks / Trade-offs

- **False holds the reader does not see.** A false "holds" ends a repair, so these are read before
  the rule is armed: the trigger (a tag-only or dispatch-only workflow, a manual or schedule-only
  GitLab job counts today); plain words before the invocation, which may spell the command without
  running it (`echo`, `true`, `coproc`) or run it in another place or environment (`env -C ../x`,
  `ETHOS_X=1`); an earlier line or `before_script` in the same GitLab shell that hides the proof's
  result or replaces the command (`set +e`, a function or an alias named `mise` or `ethos`); a
  GitHub `shell:` or `working-directory:` of the step or of `defaults.run`, and the runner's own
  default shell (PowerShell on a GitHub Windows runner, whatever a GitLab runner configures), which
  may hand the script to another program or run it elsewhere; `env:` at any level or GitLab
  `variables:`, such as `PATH`; a job's or a step's own condition (`if:`, `rules`, `when: never`,
  `only`, `except`); `allow_failure` and `continue-on-error`; and R14's condition that the arming
  release ships its repair, which this Change ships for no repository with its own generator. A
  Forge expression is read as part of a word, so one whose value holds shell operators or several
  words holds as well; GitLab resolves none, and its shell refuses one, so there the job fails where
  everyone sees it. A step that the CLI refuses, such as `--full --full`, and a redirection that
  bash reads and sh refuses or reads otherwise (`>& report.json`, `<<< x`, a descriptor above 9)
  hold as well, but their job fails where everyone sees it.
- **False gaps.** The reader asks for the model's command, so these report a gap although the job
  proves: another argument such as `--objective` or `--expect-head`; Python flags written together
  (`python -Im ethos.cli`); a path before the executable (`.venv/bin/ethos`); a flag joined to a
  redirection (`--json>report.json`); any quote, escape, `$`, glob or operator, even where bash
  reads the step as the model's command (`> "report.json"`, `&>`); a word or target that is only a
  Forge expression, and an expression that spans lines; a comment line before or after
  the command; a proof behind a Mise task, a Nox session, a GitHub composite
  action, another repository's reusable workflow or a GitLab child pipeline; a `script` that GitLab
  resolves from an `include:` file, a `!reference` tag or a nested list from a YAML anchor; and a
  GitLab file that opens with a `spec:` header document, which reads as holding no job. None of
  the fleet's proof jobs is written so today (the readers of each round read the fifteen
  repositories alike, 2026-12-13).
- **A side effect outside the verdict.** `ethos lane repair-paradigm` answers `report_only` instead
  of `conforming` in a repository whose only gap is this one, and its next action, empty before,
  is this gap's repair. The repair named the first gap left to judgment in report order, so a
  reported gap such as this one, `release-age` or `package-docstring` could stand before a gap that
  blocks; the plan now puts the gaps that block first, each kind in report order, so the next
  action is what a verdict waits on. The status and the paradigm report are unchanged: their next
  action reads only the gaps that block.
- **Shared files with `release-age-readers`.** Both edit the `reporting` list, `declaration.py`,
  `report.py`, the conforming fixture and the paradigm spec. The lane was merged with dev after it
  landed (`727845e74`); the changelog's `### Added` was the only conflict, and both sides stand.

## Migration Plan

`ethos` re-executes in the release a repository pins, so each repository sees the gap after it
moves to the release that carries the reader, beta.16 at the earliest. Nine conform on that day;
the five above and ETHOS report. Repositories with a maintaining session are told when it lands;
symphron and web-ingestion-benchmark have none, and who moves them is put to the owner then.
Rollback is the removal of the name from `reporting`, which no verdict reads.

## Open Questions

- Whether formation should write a projection declaration, so that a new repository does not carry
  the gap from its first commit: decided with the arming conditions, after 0.2.0.
