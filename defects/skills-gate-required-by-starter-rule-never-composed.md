---
title: "A gate that a starter rule requires for tracked skills is neither run nor reported"
state: "open"
since: "v0.2.0-beta.10"
workaround: >-
  Declare a `skills` gate in the repository's own gate declaration, as ETHOS's own
  `system/repository-gates.toml:79` does; not tried in an adopter.
---

The starter rule `starter.assistant-surfaces` requires the `skills` gate for `.agents/skills/**`
(`src/ethos/repository/policy/rules/compile.py:93-104`). A proof composes a packaged gate only
when its `required_for_paths` match an authored path, or as a dependency of a composed gate
(`repository/policy/quality/gate_composition.py:29-58`). The shipped `skills` row declares no
`required_for_paths` (`system/gates.toml:44-56`), and the rule's required gates are read only by
`application/plan.py`. So an adopter that tracks skills without declaring the gate proves without
it and is not told. Read on dev and at v0.2.0-beta.10; whether another gate depends on `skills`
was not rechecked, and nothing was run.
