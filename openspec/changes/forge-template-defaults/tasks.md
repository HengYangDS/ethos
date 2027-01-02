# Tasks

## 1. Default template set and mirror

- [x] 1.1 Add the one-source template table and its two renderers in
      `src/ethos/repository/paradigm/templates.py`: GitHub issue forms, their GitLab Markdown
      mirrors, the shared PR/MR text, the GitHub chooser and the provenance marker. Done when
      unit tests compare each GitLab mirror with its form (same headings in order, hints as
      HTML comments, required checkboxes as checklist items), compare PR and MR text equal,
      and check no issue form declares `labels`.
- [x] 1.2 Add the `forge-templates` reporting obligation and the gap/repair handlers: a
      missing or altered marked default is written with the marker; a marked default of a
      kind declared `none` is removed; an unmarked file and a kind declared `own` produce no
      gap and no edit. Done when tests cover each scenario of the four ADDED requirements.

## 2. Binding file and choices

- [x] 2.1 Add `templates` to `[binding.files]` in `paradigm.toml`, to `BindingRole`, and to
      the repository-paradigm requirement "The binding uses only ETHOS-defined files". Done
      when `.ethos/templates.toml` is admitted and other `.ethos/` files still report
      `binding-files`.
- [x] 2.2 Read `.ethos/templates.toml`: undeclared kind is `default`; `default`, `own`,
      `none` are accepted; an unknown kind or value is a report-only gap. Done when tests
      cover the four scenarios of the templates.toml requirement.

## 3. Verification

- [x] 3.1 Run the focused paradigm tests, ruff, arch tests and the lane precheck. Done when
      the tests pass, ruff is clean, the arch tests pass and the precheck reports 0 findings.
      Evidence: precheck ftd-pc9 on tree d1c3215d71e2 (481 files: 9682 passed, 1 skipped, 1
      xfailed; 0 findings); ruff clean; arch tests 45 files passed (ftd-fix12).
