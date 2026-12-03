+++
title = "A repair of the accepted specification tree passes for the worktree and is refused staged"
state = "open"
since = "v0.2.0-beta.1"
fixed_in = ""
workaround = "Commit the whole repair at once, so that the staged tree leaves no gap under `openspec/specs`."
+++

While `openspec/specs` holds other gaps, `ethos lane prewrite` for the worktree admits a profile's
added metadata declaration and the move of a supporting file out of `openspec/specs` as repairs,
each with a scope of its own. The staged admission, which `ethos lane prewrite --target index` and
the commit hook use, marks neither, and refuses the same change with the tree's OpenSpec gaps (for a
supporting file, `openspec_specs_root_entry_unexpected:<name>`). A commit passes only when its
staged tree leaves no gap under `openspec/specs`.

Met by a governed repository's session under 0.2.0-beta.10 on 2026-11-19 and measured in a fixture
the same day; read again in the code on 2026-12-03. The staged path that drops the marks is in
v0.2.0-beta.1; earlier releases were not read. The entry
`staged-admission-reads-working-openspec-state` concerns which tree the staged admission judges.
