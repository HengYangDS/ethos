---
title: "An empty `.git` directory below a lane's root refuses its retirement"
state: "open"
since: "v0.2.0-alpha.5"
workaround: >-
  Remove the empty `.git` directory from the lane's worktree before the retirement (read from the
  source, not run).
---

The retirement's content walk refuses `retirement_nested_repository` for any entry named `.git`
below the lane's root, and for a `.git` at the root that is not a file
(`adapters/mutation/lane_retirement/content.py:119-120`). The name alone decides, so an empty
directory, which holds no repository, refuses the retirement as a nested repository would.
Reported from another governed repository's reading on 2026-12-08; read at dev `1b38ef741` and in
v0.2.0-beta.13 on 2026-12-09, not run. `since` holds the refusal code; its condition there was not
read.
