# Design

## Context

`input_key` digests a gate's binding, the mode, blob and name of each committed path its statement
selects, and the run's named inputs (see proposal.md - Why). A provider in the table is proved
against its statement by the open-file audit event: `opened_outside` names each committed file the
provider opened that its statement does not select, and a test asserts the list is empty for every
stated provider. Python raises no audit event for `os.stat`, so `Path.exists()`, `is_file()` and
`is_dir()` pass unseen. A directory listing is seen as a listing, never as the names it returns.
The docs report makes such reads in `registry/docs/installed.py` and `registry/docs/health.py`, the
schemas provider through the same report, module-layout in
`repository/policy/layout/policy.py` (`empty_package_findings`), and skill-portfolio in
`assistants/skills/portfolio.py` (each record's path).

## Goals / Non-Goals

**Goals:**

- A stated gate whose verdict depends on which committed paths exist is keyed by them.
- The keys of command gates and unstated providers stay as they are.

**Non-Goals:**

- No observation of stats in the statement test. A hook on `os.stat` is not an audit event, and it
  would patch the standard library under every provider.
- No change to any report, its gaps or its verdict.

## Decisions

- **Every stated gate is keyed by the listing, not a declared list of providers.** The first draft
  named docs-registry and schemas in a `listing` list. The review then found module-layout with the
  same defect and skill-portfolio with a latent one. No observation can prove that a provider makes
  no stat, so a list is a rule that a provider's author must remember, and it was already incomplete
  on its first day. Keying every stated gate removes the list and the class.
- **The listing is the mode and name of each committed path.** Existence and kind are what
  `exists()`, `is_file()` and `is_dir()` answer, and a mode and a name carry both. A directory
  exists when a path below it does. A symbolic link carries its blob too, because `exists()` follows
  it and its blob is its target. The mode also separates `100644` from `100755`, which no existence
  read does. That keys slightly finer than needed and is kept, since the mode is Git's one field.
- **Content stays out.** A content change of an unselected regular file leaves every stated key,
  which is what a statement is for.

## Risks / Trade-offs

- [A stated gate's key now moves whenever any committed path is added, removed or re-moded] → A
  key that covers more than the verdict reads is the table's rule for what it cannot prove, as the
  whole-tree key of an unstated provider is. No result is reused today, so only how often two keys
  repeat changes.
- [Reads that stay outside every key] → The listing covers committed paths only. Three reads of the
  docs report remain outside it, as before this change: files inside a directory that Git ignores
  whole (the `ignored` input names the directory, not its files), an empty untracked directory on
  disk, and a target outside the repository (a `../..` relation, or a link whose target lies
  outside). They are state outside the committed tree. A report that reads them would make its gate
  open, which is a change of verdict policy and not this fix.
- [The stated gates' first comparisons after the change read `none`] → Nothing depends on an
  earlier key.
