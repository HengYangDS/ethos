---
title: >-
  A proof leaves out, without saying so, the gate that a starter rule requires for tracked skills
state: "open"
since: "v0.2.0-beta.9"
workaround: >-
  Declare a `skills` gate in the repository's own gate declaration, as ETHOS's own
  `system/repository-gates.toml:79` does under the legacy provider name of the entry
  `shipped-gates-noted-as-legacy-provider-names`, or name `skills` in a focused proof; neither was
  tried in an adopter.
---

The starter rule `starter.assistant-surfaces` requires the `skills` gate for `.agents/skills/**`
(`src/ethos/repository/policy/rules/compile.py:93-104`). A proof composes a packaged gate when its
`required_for_paths` match an authored path, when the proof names it, or as a dependency of a
composed gate (`src/ethos/repository/policy/quality/gate_composition.py:29-58`). The shipped
`skills` row declares no `required_for_paths` (`system/gates.toml:44-56`), and no shipped gate
depends on it: the only `depends_on` there is `openspec` on `schemas`. The rule's required gates are
read only by `src/ethos/application/plan.py`, so `ethos plan` names the gate, but a proof that does
not name it proves without it and is not told. Noted on 2026-11-27; read on dev and at v0.2.0-beta.9
on 2026-12-09, and nothing was run.
