## ADDED Requirements

### Requirement: A repository declares its screen surface

A repository profile MAY declare `[screen] modules`: a list of exact tracked file paths or
directory roots ending in `/`, the complete set of modules that may write standard output or
standard error. A repository that declares none has an empty set. When the profile is valid, the
paradigm report SHALL name, as `repository_paradigm_screen_output:.ethos/profile.toml`, each entry
that names no tracked path.

#### Scenario: A declared module names a tracked file

- **WHEN** `.ethos/profile.toml` holds `[screen] modules = ["src/app/presentation.py"]` and
  `src/app/presentation.py` is tracked
- **THEN** the paradigm reports no screen gap for that entry.

#### Scenario: A declared module names no tracked path

- **WHEN** `.ethos/profile.toml` holds `[screen] modules = ["src/app/gone.py"]` and no tracked
  file has that path
- **THEN** the paradigm reports `repository_paradigm_screen_output:.ethos/profile.toml` among its
  reported gaps and not among its required gaps.

#### Scenario: A directory root covers the files below it

- **WHEN** `.ethos/profile.toml` holds `[screen] modules = ["internal/terminal/"]` and
  `internal/terminal/render.go` writes to standard output
- **THEN** the paradigm reports no `screen-output` gap for `internal/terminal/render.go`.

### Requirement: Output to the screen goes through the declared modules

The paradigm report SHALL name, as `repository_paradigm_screen_output:<path>`, each authored
non-test source file that writes to standard output outside the declared screen modules, and each
file that writes a compact JSON document to standard output, declared module or not. The
obligation SHALL be reporting: its gaps SHALL NOT block, and `pre-commit` SHALL admit a staged
file that has one. The repair SHALL name the contract section and the reference implementation.

#### Scenario: A file outside the declared modules prints to standard output

- **WHEN** `src/app/cli.py` holds `print(result)` and no `[screen].modules` entry covers it
- **THEN** the paradigm reports `repository_paradigm_screen_output:src/app/cli.py` among its
  reported gaps and not among its required gaps.

#### Scenario: A declared module prints to standard output

- **WHEN** `src/app/presentation.py` holds `print(result)` and `[screen].modules` names it
- **THEN** the paradigm reports no `screen-output` gap for that file.

#### Scenario: A declared module prints compact JSON

- **WHEN** `src/app/presentation.py` is a declared module and holds
  `print(json.dumps({"ok": True}, sort_keys=True))`
- **THEN** the paradigm reports `repository_paradigm_screen_output:src/app/presentation.py`.

#### Scenario: A declared module prints an indented JSON document

- **WHEN** `src/app/presentation.py` is a declared module and holds
  `print(json.dumps({"ok": True}, indent=2))`
- **THEN** the paradigm reports no `screen-output` gap for that file.

#### Scenario: A write inside a string literal or a comment

- **WHEN** `src/app/probe.py` holds a triple-quoted script whose text contains `print(x)` and no
  statement writes to standard output
- **THEN** the paradigm reports no `screen-output` gap for that file.

#### Scenario: A test file writes to standard output

- **WHEN** `tests/test_cli.py` holds `print(captured)` and the Python test convention names it
- **THEN** the paradigm reports no `screen-output` gap for that file.

#### Scenario: A Go command prints a value

- **WHEN** `cmd/app/main.go` holds `fmt.Println(result)` and no `[screen].modules` entry covers it
- **THEN** the paradigm reports `repository_paradigm_screen_output:cmd/app/main.go`.

#### Scenario: A JavaScript module logs compact JSON

- **WHEN** `src/report.mjs` holds `console.log(JSON.stringify(result))` and no `[screen].modules`
  entry covers it
- **THEN** the paradigm reports `repository_paradigm_screen_output:src/report.mjs`.

### Requirement: Diagnostics go through the structured logger

The paradigm report SHALL name, as `repository_paradigm_structured_logging:<path>`, each authored
non-test source file that writes directly to standard error outside the declared screen modules.
A JSON line on standard error SHALL be a gap only under the same condition. The obligation SHALL
be reporting: its gaps SHALL NOT block, and `pre-commit` SHALL admit a staged file that has one.

#### Scenario: A file outside the declared modules writes to standard error

- **WHEN** `src/app/cli.py` holds `print(error, file=sys.stderr)` and no `[screen].modules` entry
  covers it
- **THEN** the paradigm reports `repository_paradigm_structured_logging:src/app/cli.py` among its
  reported gaps and not among its required gaps.

#### Scenario: A declared module writes a JSON log line to standard error

- **WHEN** `internal/admission/events.py` is a declared module and holds
  `sys.stderr.write(json.dumps(event, sort_keys=True) + "\n")`
- **THEN** the paradigm reports no `structured-logging` gap and no `screen-output` gap for it.

#### Scenario: A file outside the declared modules writes a JSON log line

- **WHEN** `src/app/runner.py` holds `print(json.dumps(event), file=sys.stderr)` and no
  `[screen].modules` entry covers it
- **THEN** the paradigm reports `repository_paradigm_structured_logging:src/app/runner.py` and no
  `screen-output` gap for that file.

### Requirement: The screen obligations read declared forms per language

Each code language row SHALL declare the forms for standard-output writes, standard-error writes
and compact JSON on standard output as regular expressions; each SHALL compile when the
declaration loads. The scan SHALL blank comments and string literals before the forms match, SHALL
read only authored files that the language's own test convention does not name, and SHALL skip
received paths and languages that declare no form.

#### Scenario: A comment mentions a print

- **WHEN** `src/app/notes.go` holds only the comment `// fmt.Println(x)` and no statement writes
  to standard output
- **THEN** the paradigm reports no `screen-output` gap for that file.

#### Scenario: A language declares no screen forms

- **WHEN** `tools/setup.sh` holds `echo done` and the shell language row declares no screen form
- **THEN** the paradigm reports no screen gap for that file.

#### Scenario: A received file writes to standard output

- **WHEN** `vendor/lib/print.go` is marked vendored and holds `fmt.Println(result)`
- **THEN** the paradigm reports no `screen-output` gap for that file.
