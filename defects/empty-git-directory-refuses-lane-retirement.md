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
(`src/ethos/adapters/mutation/lane_retirement/content.py:119-120`). The name alone decides, so an
empty directory, which holds no repository, refuses the retirement as a nested repository would.
Reported from another governed repository's reading on 2026-12-08; read at dev `1b38ef741` and in
v0.2.0-beta.13 on 2026-12-09, not run. v0.2.0-alpha.5 holds the same condition.

A second instance of the same class, measured 2026-12-14 at 20:43 local by one governed
repository's session under 0.2.0-beta.14 and read in this product's code at the accepted head
`6903eb095`: a pytest scratch repository (`git init` under `build/`, a path the repository ignores)
refused its lane's retirement with the same `retirement_nested_repository`. `_snapshot` walked the
whole tree and refused every non-root `.git`; it read no ignore rule, so what Git never carries in
history decided the retirement as a tracked submodule would.

Repaired in the Change `refusal-repairs`, not yet released: `_snapshot` reads the ignored
directories once per snapshot
(`git ls-files --others --ignored --exclude-standard --directory -z`) and refuses only a `.git` that
Git carries — tracked, or untracked and not ignored — while still binding every entry it walks for
drift and recovery. The regressions are in `tests/unit/lanes/retirement/test_content.py`; this
defect's own empty-directory case is one of them.
