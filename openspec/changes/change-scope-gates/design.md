# Design

## Context

See the [proposal](proposal.md).

- `ethos plan --changed` observes changed paths and calls `matching_rule_gates` in
  `src/ethos/application/plan.py`. The function compiles rules from
  `src/ethos/repository/policy/rules/compile.py`, matches each rule's `path_globs` against the
  changed paths, and returns matched rules, their deduplicated `required_gates` and the
  compiler's `compile_gaps`. A path that matches no rule is simply absent from the result, and
  an empty gate list is indistinguishable from a repository whose paths need nothing.
- The rule contract in `src/ethos/contracts/rules.py` has `path_globs` (required) and
  `required_gates` (may be empty); it has no field that relates one rule to another.
- Consumer knowledge lives in each repository's own scope script. Archify's
  `scripts/ci-scope.mjs` encodes it as hand-written flags (`sharedRenderChanged`,
  `own('erd'); own('class')`) and defaults unknown paths to the complete gate set.
- The full gate set for a repository is the gate set a full proof runs for it, derived from the
  repository's compiled gate policy and proof-set declaration (`system/gates.toml`, quality spec
  `Singular Gate Declaration`). `compile_rules` today builds its `gate_definitions` from the
  starter rules' `required_gates` only, which is neither the repository's configured gates nor
  the full proof set, and `matching_rule_gates` skips a required gate whose definition is absent
  from that map.

## Goals / Non-Goals

Goals:

- An unmatched changed path or a compilation gap selects the complete gate set, never a smaller
  one.
- A rule can name the rules whose subjects it consumes, and selection closes over those names
  transitively and reports why each gate was selected.
- Existing narrowed selections for repositories that declare no consumer relationships keep the
  same gates.

Non-Goals:

- Replacing archify's `scripts/ci-scope.mjs`. The trial is read-only and the script stays until
  archify's own Change retires it.
- Deriving consumer edges from parsed imports or build files. No repository exhibits such a
  declaration yet; think wide, build narrow: the rule field is the extension point, a later
  Change can fill it from native analysis.
- Changing what `ethos prove` runs without `--changed` or which gates a full proof requires.
- Selecting individual tests; the existing test-selection requirement keeps that owner.

## Decisions

1. **Consumer relationships are rule ids on the rule, not path globs.**
   A rule gains an optional ordered field `consumes_rules` (empty by default). A rule id is the
   resolved rule set's one unique identity; a path-glob reverse lookup would need a complete
   enumeration of repository paths that a plan does not observe. The closure runs over rule ids:
   a changed path selects rule A directly; every rule whose `consumes_rules` names A is selected
   next, and so on to a fixed point. A visited set makes cycles terminate.
2. **Unknown consumer ids are compilation gaps.**
   `compile_rules` validates every `consumes_rules` entry against the resolved rule ids and adds
   a deterministic compile gap for an absent id, as it already does for other rule gaps. A rule
   set with any compile gap cannot produce a narrowed selection, so the gap also triggers the
   complete gate set. This keeps an invalid declaration from silently dropping a consumer.
3. **The complete gate set is the full proof's gate set, from one owner.**
   The compiler exposes the repository's full proof gate set from the same compiled gate policy
   that a full proof uses, and the fallback selects exactly that set. It is not the starter
   rules' `required_gates`, which omits configured rules' gates and differs from what a full
   proof runs. The plan marks each fallback-selected gate's reason with the fallback sentinel, so
   the reader can tell a gate that matched a rule from one that ran only because the scope was
   incomplete.
4. **Required gates resolve against the repository's declared gate set.**
   Every `required_gates` entry of every matched rule is resolved against every gate the
   compiled gate policy declares, not the starter-only `gate_definitions` map. A configured rule
   that names a declared gate outside the starter set (for example `openspec`) therefore selects
   that gate instead of being skipped. An entry absent from the declared gate set is a
   compilation gap; a narrowed selection never matches a rule and silently selects fewer gates
   than the rule declares.
5. **Rule-selection conflicts still yield no partial rule list.**
   `Resolved rule identity has one active definition` keeps its contract: a conflicting rule set
   exposes no partial executable rule selection. The complete gate set is a fallback of gate
   selection, not a partial rule selection, and the plan reports the rule gap that caused it.
6. **The existing no-op for zero changed paths is unchanged.**
   `Empty changed scope closes without historical intent` stays: no gates and an empty plan,
   not the complete set. The fallback only applies once at least one changed path exists.
7. **Reasons live in the plan result, not in a second ledger.**
   Each required gate's entry carries its rules and reasons; the plan's scope state derives from
   the same inputs. No persisted selection manifest is written.

## Risks / Trade-offs

- **More gates than before on repositories with unmatched paths.** This is intentional: those
  runs were selecting fewer gates than their changed paths warranted. The impact is CI time, not
  correctness, and a repository that wants narrower scope declares rules that cover its paths.
- **Consumer edges can be declared wrongly.** The field records what the repository declares; a
  missing edge still fails closed only if a changed path itself matches no rule. A wrong edge
  that drops a real consumer is the same risk as a wrong path glob today. The plan's per-gate
  reasons make the edges reviewable.
- **Complete-gate fallback depends on the compiled gate definitions being complete.** If a
  profile's gate declaration is itself incomplete, the fallback cannot invent missing gates; the
  existing gate-declaration proofs own that gap.

## Migration Plan

No stored data or persisted selection changes. Existing repositories keep their rules; the new
field defaults to empty and the fallback applies to paths that previously matched nothing. The
command reference is updated in the same Change.

## Open Questions

None.
