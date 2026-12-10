# Design

## Context

See the [proposal](proposal.md). Five places read the format policy through
`canonical_resource(".config/checks/format-selection/policy.toml")`: the authored text selection,
the format ownership audit and the received paths in `adapters/gates/native/inputs.py`, the
formatter's file selection in `adapters/gates/formatting.py`, and the staged text check in
`adapters/repo/hook/staged_text.py`. Under a source runner that name resolves to the repository's
own file; under an installed runtime it resolves to the copy in the runtime's package. `_carriers`
reads the repository's file as an increment unless it is that same path, so only a source runner
recognizes ETHOS's own policy.

The gate policy already recognizes the product's own repository under any runtime:
`_builds_running_product` in `adapters/repo/gate_policy.py` reads the tree's `pyproject.toml` and
compares its `project.name` with the running distribution, and such a tree supplies its own gate
data.

## Goals / Non-Goals

**Goals:**

- One rule tells a tree that builds the running product, and every format policy reader uses it.
- A source runner and an installed runtime give the same format results on the product's own tree.

**Non-Goals:**

- Moving the product's policy out of `.config/checks/format-selection/`, or changing the wheel
  projection of resources.
- Changing an adopter's increment rules or its error codes.
- Other shipped resources that a runtime reads for a repository; one that needs the same choice
  joins through the shared rule in its own Change.

## Decisions

1. **The package manifest decides, as it does for the gate policy.** The running-product rule
   moves from `gate_policy.py` to `repository/release/identity.py`, which owns product and
   distribution identity, as a function of the manifest bytes, so the gate policy can keep reading
   them at its tree reference and the format readers from the worktree. Alternatives: comparing
   the repository's policy bytes with the shipped copy holds only while the runtime was built from
   the same policy, so a lane that edits the policy would still be refused; moving the product's
   policy to a product-only path would make ETHOS an adopter with an empty increment, but would
   change the wheel projection and every reader of the path, and would judge ETHOS's lanes by the
   runtime's older copy instead of their own.
2. **One function selects the governing policy.** `format_selection.py` gains a function that
   returns the repository's own file when its manifest declares the running distribution, else
   the shipped resource; the five readers call it instead of `canonical_resource`. `_carriers`
   keeps its path comparison, which now holds under both runtimes for the product's own tree.
3. **The source-budget reader imports the path constant** from `format_selection.py` instead of
   declaring a second copy of the same path.

## Risks / Trade-offs

- [A fork that keeps the package name `ethos` is judged by its own full policy] → That tree builds
  the product, as a source runner already treats it.
- [The staged text check of a lane now reads the lane's own canonical-text rows instead of the
  shipped rows] → This removes the trade-off that `staged-text-installed-policy` accepted; the
  source-format gate already judged the lane's own rows.
