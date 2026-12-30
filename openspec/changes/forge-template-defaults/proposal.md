# Proposal

## Why

Governed repositories have no shared pull request, merge request or issue templates, so each
one invents its own or has none. The owner asked on 2026-12-30 for ETHOS to ship one default
forge template set (research brief: `forge-template-research-20261230.md`), and 契约文档 wrote
the requirements in the shared notes `forge-template-defaults-spec.md`: one source per issue
kind, GitHub issue forms mirrored by GitLab Markdown, provenance markers, restore of marked
defaults, and a per-repository choice in `.ethos/templates.toml`.

## What Changes

- ETHOS ships one default template set: GitHub `.github/PULL_REQUEST_TEMPLATE.md`,
  `.github/ISSUE_TEMPLATE/{bug_report,feature_request,task}.yml` and `config.yml`; GitLab
  `.gitlab/merge_request_templates/Default.md` and `.gitlab/issue_templates/{Bug,Feature,Task}.md`.
- Each repository receives the files of the forges its publication peers name, each with the
  provenance marker (`<!-- ethos:template default v1 -->` or `# ethos:template default v1`).
- A missing marked default, a marked default differing from the shipped one, or a marked
  default of a kind declared `none` is reported; the repair writes or removes the file. An
  unmarked file at a default path is the repository's own and is never overwritten.
- `.ethos/templates.toml` maps a kind to `default`, `own` or `none`; it joins the ETHOS
  binding file set in the repository-paradigm requirement "The binding uses only ETHOS-defined
  files".
- The obligation `forge-templates` is reporting.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- repository-paradigm: the requirement "The binding uses only ETHOS-defined files" admits
  `.ethos/templates.toml`; four ADDED requirements: the default forge template set, the
  GitLab mirror of the GitHub forms, the provenance marker and restore rule, and the
  `.ethos/templates.toml` choice.

## Impact

- Product code under `src/ethos/repository/paradigm/` (a new templates reader and repair
  handlers), the paradigm contract `src/ethos/contracts/paradigm/paradigm.toml`, shipped
  template resources carried by the wheel, and the repository-paradigm specification.
- No existing requirement is removed; the binding file set grows by one role.
