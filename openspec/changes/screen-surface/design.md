# Design

## Context

See `proposal.md` — Why. The owner's design is recorded at
`build/runtime/work/ux-conformance/design-20261220.md` (confirmed 2026-12-20). ETHOS already has
the two carriers the standard needs: the product design contract, whose anchors and projections a
design-integrity check keeps, and the repository paradigm report, which `status`, `audit`, the
paradigm gate and `pre-commit` read. A new paradigm obligation enters as reporting
(`repository-paradigm`, "A new obligation enters as reporting"), so it changes no verdict during
the 0.2.0 freeze (DR-0029, DR-0035: "A rule that enters in the reporting state and changes no
verdict is not a new rule of the freeze"). `positive-contract` is the precedent: a declared
reporting obligation, a module per obligation read by the report, and a repair per gap.

## Goals / Non-Goals

**Goals:**

- One statement of the screen and log standard in the product design contract, read through the
  guidance that `ethos status` reports.
- One declaration of each repository's screen surface, and two obligations that report the files
  outside it and any compact JSON on standard output.
- Forms declared per language row, measured on the governed repositories' languages.
- ETHOS itself reports neither gap once its own declaration and repair land in the next
  Change `screen-surface-ethos`.

**Non-Goals:**

- Arming either obligation, and editing another governed repository. Each repository repairs in
  its own Change once it selects the release that carries this Change.
- A shared renderer library for products to import: products would depend on the governance tool
  at run time, and the reference is aigw-cli's Go `internal/terminal`. The shared part is the
  contract and the check.
- Checking layout, wrapping, colour or whether a logged record holds a secret. A regular
  expression cannot judge them; the contract states them and the repository's Change and reviewer
  judge them.
- Adding `ok` to `ethos status --json`: its published wire shape opens `schema_version`,
  `command`, `verdict`, `state`; the contract admits the closed verdict a program already
  declares beside `ok`.

## Decisions

### The standard is one section of the product design contract

`## Screen Surface` states the human frame, the machine document, the log form and the exit
status; its anchor `screen-surface` joins `documents.design_owner.required_anchors` in
`paradigm.toml`, so the existing design-integrity check (`design_canonical_owner_anchor_missing`)
keeps it. Every repair line, guidance line and repository Change cites the section instead of
restating it.

### A repository declares its screen surface in its profile

`.ethos/profile.toml` gains the optional section:

```toml
[screen]
modules = ["src/app/presentation.py", "internal/terminal/"]
```

An entry is an exact tracked path or a directory root ending in `/`, the convention `record_roots`
already uses. Absent means empty. Considered:

| Approach                                      | Reading the repository's choice | A rule people remember | Reason                                                                           |
| --------------------------------------------- | ------------------------------- | ---------------------- | -------------------------------------------------------------------------------- |
| Profile `[screen] modules` (chosen)           | declared, exact set             | no                     | The profile already owns repository-wide declarations.                           |
| A directory-name convention (`presentation/`) | inferred                        | yes                    | Not every repository names its module alike; aigw-cli keeps `internal/terminal`. |
| A list held by ETHOS                          | stored outside the repository   | no                     | A second authority for the repository's own layout.                              |

The loader (`profile.py`, `extra="forbid"`) adds a `ScreenPolicy` model with the same path
validation `RepositoryPathTuple` gives. The paradigm treats an entry as a prefix when it ends in
`/` and as an exact path otherwise.

### Two reporting obligations in the existing paradigm channel

`reporting` gains `screen-output` and `structured-logging`. Considered:

| Approach                                 | Reaches every repository                                | Changes a verdict now | Reason                                                                                               |
| ---------------------------------------- | ------------------------------------------------------- | --------------------- | ---------------------------------------------------------------------------------------------------- |
| Paradigm obligations, reporting (chosen) | yes, through `reported_gaps` and `lane repair-paradigm` | no                    | The paradigm owns reporting obligations and per-gap repairs.                                         |
| A gate in `system/gates.toml`            | yes, through proof                                      | yes                   | A gate has no reporting state; it is a new rule under the freeze and would reread the same carriers. |
| Guidance alone                           | yes, through `ethos status`                             | no                    | The shared rules already asked for good output; nothing found the bypassing files.                   |

Setting the `reporting` entry is enough: `RepositoryParadigm.armed(obligation)` is false for a
declared reporting obligation. No other registry, document or command is added.

### Forms are declared per language row and matched after blanking

Each `[[language]]` row gains `screen_stdout`, `screen_stderr` and `compact_json`: regular
expressions compiled when the declaration loads, as `negations` already are. Measured forms only
(the governed repositories write Python, Go, JavaScript/TypeScript and Rust; shell, PowerShell,
batch, SQL, CSS, SCSS and HTML declare none until a repository in one of them needs them).

| language                         | stdout                                                             | stderr                                                        | compact JSON on stdout                                                            |
| -------------------------------- | ------------------------------------------------------------------ | ------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| python                           | `print(` with no `file=` or `file=sys.stdout`, `sys.stdout.write(` | `print(..., file=sys.stderr)`, `sys.stderr.write(`            | a stdout write of `json.dumps(` without `indent`                                  |
| go                               | `fmt.Print*`, `fmt.Fprint*(os.Stdout, …)`, `os.Stdout.Write(`      | `fmt.Fprint*(os.Stderr, …)`, `os.Stderr.Write(`, `log.Print*` | `fmt.Print*(…json.Marshal(…)…)`, `json.NewEncoder(os.Stdout)` without `SetIndent` |
| javascript, typescript, jsx, tsx | `console.log(`, `process.stdout.write(`                            | `console.error(`, `console.warn(`, `process.stderr.write(`    | a stdout write of `JSON.stringify(` without a space argument                      |
| rust                             | `print!`, `println!`                                               | `eprint!`, `eprintln!`                                        | a stdout print of `serde_json::to_string(`                                        |

Before a form matches, the file's comments and string literals are blanked: Python through its
tokenizer (`tokenize`, including t-string literals), every other language through its declared
Pygments lexer, whose string and comment token spans are replaced by spaces. Line breaks are then
joined to spaces while the innermost open bracket is `(` or `[`, and Python backslash continuations
likewise, so a call split across lines reads as one line; a brace block keeps its own lines even
inside an open parenthesis, because in Go, Rust and JavaScript it opens a body and joining it would
let a lookahead read a later statement's arguments. A Python brace opens only a dict or set
literal, so inside an open parenthesis or bracket its lines join as well, keeping
`json.dumps({...}, indent=2)` and `print({"a": ...}, file=sys.stderr)` calls on one line; a
top-level literal keeps its lines apart. This is what leaves an embedded probe script
(`src/ethos/.../dependency_supply.py` holds `print(json.dumps(...))` in a triple-quoted string)
and a commented-out call unreported. Files reach the blankers through `tracked_text`, read as
UTF-8 with a leading byte-order mark dropped and universal newlines, so a CRLF file is
normalized like the lexer does. Test files (the language's `tests` patterns, the same names for
every JavaScript dialect, so a `.test.ts` or `.spec.tsx` file is skipped as `.test.js` already
was; the list repeats in the four rows because the TOML declaration holds no shared reference),
received paths and the verified retained originals are out of scope, as in `positive-contract`
(`authored - received`).

The Go `fmt.Print` branch names a call (`fmt.Print*(`), not a bare reference: a line holding
`p := fmt.Print; json.Marshal(v)` reported compact before the reference was narrowed and reports
nothing now. Go's `json.NewEncoder` form admits the trailing comma of a multi-line gofmt call
(`json.NewEncoder(\n\t\tos.Stdout,\n\t)`), and the Rust macro forms admit all three delimiters
(`(`, `[`, `{`).

A form never reads past a statement boundary (`;` on one line), and the Python `file=` guard and
stderr form read only `print`'s own top-level arguments, with a parenthesized group that nests five
levels deep: `print(frame); print(json.dumps(log), file=sys.stderr)` is the stderr log and not
compact JSON, `print(load(file=p))` and `print(file == path)` are stdout writes,
`print(dump(x, file=sys.stderr))` is a stdout write rather than a log, and
`print(f(g(h(x))), file=sys.stderr)` is the stderr log. The Python compact JSON form scans the same
top-level arguments for `json.dumps(` and bounds its `indent` lookahead to them, so a `print` in
one dict entry and a `json.dumps` in a sibling entry do not pair, and an `indent` in a later
argument does not hide an earlier compact dump; a `json.dumps` inside a nested call
(`print(f(json.dumps(x)))`) is not reported. The JavaScript space lookahead counts the top-level
commas of the `JSON.stringify` call: a parenthesized expression, an array or an object nests five
levels deep and reads as one argument, and the call is indented only when a third top-level
argument follows the second and is not `0`, the third argument being the text between the second
and the next top-level comma or the closing parenthesis. A trailing comma is not an argument:
`JSON.stringify(x, null, 0,)` reports compact, `JSON.stringify(x, null, 2,)` does not, and
`JSON.stringify(x, null,)` and `JSON.stringify(x, null, )` leave no third argument and report
compact. The second argument is not inspected: `JSON.stringify` ignores a replacer that is
neither a function nor an array, so `JSON.stringify(x, 1, 2)` is indented and accepted, and a
variable third argument (`space`) is accepted as unknown. So `JSON.stringify([a, b, c])` and
`JSON.stringify(f(a, b, c))`
report compact, as does `JSON.stringify({ a: { b: { c: 1 } } }, null, 0)`, while
`JSON.stringify(f(g(h(x))), null, 2)`, `JSON.stringify({ a: { b: { c: 1 } } }, null, 2)`,
`JSON.stringify(x, 1, 2)` and a replacer spelled `["id", "name"]`, `(k, v) => v` or
`opts.replacer` before a third argument report nothing.

The cell of a gap is the file, so its identity holds while lines move:
`repository_paradigm_screen_output:<path>` and
`repository_paradigm_structured_logging:<path>`. A compact JSON document on stdout is reported
even inside a declared module: the presentation module is the one place that must emit the
indented document. A JSON line on stderr is the structured log form; it is reported only outside
the declared modules and only under `structured-logging`. A `[screen].modules` entry that names no
tracked path is reported on `.ethos/profile.toml` under `screen-output` (the declaration is the
positive contract, and an entry that names nothing is a stale promise).

`screen_output.py` (new, under `src/ethos/repository/paradigm/`) reads the declaration and yields
both kinds of gap; `report.py` calls it beside `positive_contract_gaps`. `repair-paradigm`
previews the repair text; there is no deterministic repair (as with `positive-contract`).

### Survey before the first new file

`tool-survey` ran on 2026-12-20 for this capability: no deployed Skill, library Skill, agent CLI
or installed tool on the host detects raw screen writes or compact JSON per language; Ruff,
ESLint and `go vet` have no such rule. The scan therefore lives in the paradigm module.

### Guidance

`src/ethos/resources/skills/ethos-repository-work/SKILL.md` gains one sentence at the status step
where reported gaps are already named: a repository whose reported gaps include `screen-output`
or `structured-logging` reads `Screen Surface` in the product design contract and renders through
its presentation module, with aigw-cli `internal/terminal` as the reference.

### ETHOS first, in the next Change

ETHOS's own declaration and repair are delivered by the next Change `screen-surface-ethos`, which
opens once this Change is the accepted runtime. The installed hook runtime validates
`.ethos/profile.toml` with the strict profile model of accepted dev and refused the section as
`extra_forbidden:screen`; the model first enters with this Change, so the writer follows the
reader. The follow-up declares ETHOS's own `[screen] modules`, read from the scan once the
obligation exists: the CLI output, entry and reference modules (`src/ethos/surface/cli/output.py`,
`src/ethos/cli.py`, `src/ethos/surface/cli/reference.py`), the modules that write structured event
lines to stderr (hook protocol, host admission, proof operation, native supply materialization,
Nox), the `tools/ci` CLI modules that write to the screen, and the Node gate helpers under
`src/ethos/adapters/` that write their JSON result to standard output
(`gates/javascript/*.mjs`, `gates/prettier-ignored.mjs`, `gates/provenance/archive.mjs`,
`openspec/*.mjs`). Two compact JSON prints in `tools/ci/dependency_audit.py`, one in
`tools/ci/delivery/acceptance/mcp.py`, and the compact `JSON.stringify` output of the six Node
helpers take an indent (`indent=2`, or `null, 2` for `JSON.stringify`); their callers read the
JSON with `json.loads`. `ethos status --json` already meets the document standard. Measured on
the lane with the profile read as empty, the scan reports 29 gaps over 25 files before the
declaration and the repairs, and none after; the obligation adds about 0.7 s (median of three
runs, 4,135 tracked paths) to the paradigm report.

## Risks / Trade-offs

- A write spelled through an alias (`p = print; p(x)`) or a logger wrapper is not found → the
  contract carries it; a measured form joins as a declared row.
- Blanking through Pygments is approximate for template literals in JavaScript → the lexicon
  treats them as strings, so a `JSON.stringify` inside a template is not reported; the opposite
  error is a reported gap, which blocks nothing.
- A `SetIndent` call on a line after `json.NewEncoder(os.Stdout)` is not seen → that encoder
  write (the `enc := json.NewEncoder(os.Stdout)` then `enc.SetIndent("", "  ")` idiom, recorded
  by test `go-json-encoder-next-line-setindent`) reports as compact JSON; reporting only. An
  unbalanced bracket in blanked text can join lines across a call boundary, which may report or
  miss a gap; neither blocks.
- Blanking turns a string space argument into spaces, so the third argument reads as absent:
  `JSON.stringify(x, null, "")` (compact) reports correctly and `JSON.stringify(x, null, "\t")`
  (tab-indented) reports compact as a false positive; reporting only.
- A bracketed group is read five levels deep, as the language rows' comments and the module
  docstring state → a call whose first argument nests six levels
  (`JSON.stringify(f(g(h(i(j(k(x)))))), null, 2)`) reports as compact, and a `print` whose `file=`
  sits after a six-level call reports as stdout and not as a log; a Python `json.dumps` inside a
  nested call (`print(f(json.dumps(x)))`) is not reported; reporting only.
- The scan reads every authored source file once per report → its share of the report is measured
  on ETHOS before the proof and recorded in `tasks.md`.
- A repository that declares nothing sees one gap per file that writes to the screen; this is the
  intended pressure to declare its modules.

## Migration Plan

Reporting only: no verdict changes in any repository when the release lands. After publication,
an ETHOS session scans every governed repository at its current `dev`/`main` head, writes the
rows to `build/runtime/work/ux-conformance/fleet-gaps-20261220.md`, and sends each repository's
owning session its rows. Each repository repairs in its own Change. Arming either obligation is a
later release's decision.
