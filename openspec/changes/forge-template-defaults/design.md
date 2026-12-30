# Design

## Context

See proposal.md - Why and the spec delta. The paradigm report
(`repository/paradigm/report.py`) gathers `ParadigmGap`s by obligation and carrier; the
repair plan (`repository/paradigm/repair.py`) edits the gap's carrier through a handler
keyed by obligation. A reporting obligation is named in `paradigm.toml` `reporting` and does
not block. Binding files are declared in `paradigm.toml` `[binding.files]` and validated
against `BindingRole`.

## Goals / Non-Goals

**Goals:**

- One source for each issue kind; GitHub issue forms and GitLab Markdown are rendered from it.
- A reporting obligation `forge-templates` that reports missing, altered or `none`-removed
  marked defaults, and never touches unmarked files.
- A repair that writes the shipped default with its marker or removes a marked default.
- `.ethos/templates.toml` as the fifth binding file.

**Non-Goals:**

- No CI job that enforces required fields on GitLab (the mirror gap stays a documented gap).
- No organisation-level `.github` repository or GitLab group templates; files are materialised
  in each repository.

## Decisions

- **One source per kind.** A small table in `repository/paradigm/templates.py` holds each kind's
  title, description and fields (label, hint, required, kind of field). Two renderers produce
  the GitHub YAML form and the GitLab Markdown mirror from it, so headings, order, hints and
  required checkboxes cannot drift. The PR/MR template is one Markdown text rendered for both
  forges.
- **Provenance marker.** The first line is `<!-- ethos:template default v1 -->` for Markdown
  and `# ethos:template default v1` for YAML forms. The version is one constant; a file is a
  marked default only when its first line is the current marker. An unmarked file is the
  repository's own.
- **Choices.** `.ethos/templates.toml` is a flat table `[templates]` mapping kind
  (`change`, `bug`, `feature`, `task`) to `default`, `own` or `none`; an undeclared kind is
  `default`. The GitHub chooser `config.yml` is not a kind: it is written for every GitHub
  peer like a default and follows the same marker rule. A value outside the three words, or
  an unknown kind, is a `forge-templates` gap whose repair is report-only.
- **Which forges.** The forge peers come from `.ethos/release.toml` `[[publication.peers]]`
  ids (`github`, `gitlab`), the same peer list the release binding already reads.
- **Repair.** Missing or altered marked default → write the shipped text (with marker);
  `none` with a marked default present → remove the file (`CarrierEdit.after = None`).
  Unmarked files and `own` kinds produce no gap and no edit.

## Risks / Trade-offs

- [GitLab cannot require fields] → the mirror carries required checkboxes as checklist items
  and hints as HTML comments; a required-field CI check is out of scope.
- [A repository's existing unmarked template is shadowed] → never: an unmarked file is read
  as `own` and produces no gap.
- [The default set version changes] → the marker version is one constant; a changed marker
  makes old marked files unmarked (read as `own`), which the design accepts until a migration
  writes the new marker.
