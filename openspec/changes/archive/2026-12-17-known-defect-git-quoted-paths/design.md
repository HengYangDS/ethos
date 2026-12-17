# Design

## Context

See proposal.md - Why. The entry records one behavior: a Git read whose output carries a non-ASCII
path is parsed as if Git printed the path as it is, while the environment ETHOS gives Git leaves
`core.quotePath` at its default. Nothing in the product reads `defects/`; the entry exists for the
person who meets the refusal and for whichever Change carries the repair.

## Goals / Non-Goals

**Goals:** one entry in the YAML front matter form that names what a person sees, the diff read,
the two status reads and the path check that refuse it, the reporting session and what this session
verified, the workaround, and a `since` that resolves to the first release containing these commits;
a changelog line.

**Non-Goals:** the repair (`-z` on the diff and status reads, and a `_dirty_entries` that reads
NUL-delimited records), and any gate, test or shipped file reading `defects/`.

## Decisions

- **`since` is the first tag containing the commits that wrote these lines**, `v0.2.0-alpha.5`
  (`180a8150b`, `d2c0dfe1a`, `c27970b49`, `01312f13d`, `a4d07a89c`, `5330cd69c`, `e21a2561d`), not
  the release at which the report was met; the existing entries state the field the same way.
- **The entry separates the report from the source reading.** The refusal on 0.2.0-beta.15 is the
  reporting session's report; the source was read at `22693c19b` for this entry, and the refusal
  was not reproduced here.
- **The workaround is the reporting session's reading**: an indexed Git configuration overlay
  (`GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.quotePath GIT_CONFIG_VALUE_0=false`) in the proof's
  environment. In the source, `git_environment` validates and merges an inherited overlay
  (`_git_config_overlay`), so the setting reaches `committed_change_paths`; the effect of the
  setting was not measured here.
- **No spec delta.** No requirement or shipped behavior changes, and the Change sets `skip_specs`.

## Risks / Trade-offs

- The workaround names `core.quotePath`, which decides only how non-ASCII bytes are written; a path
  that holds a newline, a double quote or a backslash is still quoted, and only `-z` in the repair
  covers it. The entry does not claim the workaround covers those paths.
