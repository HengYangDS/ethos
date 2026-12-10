## Why

An installed runtime refuses ETHOS's own format policy, while a source runner in the same checkout
accepts it. To tell the product's own policy from an adopter's increment, the format policy readers
compare paths: the shipped copy of an installed runtime is never the repository's file, so ETHOS's
whole `.config/checks/format-selection/policy.toml` is read as an increment, which may declare
only byte-bound carriers, and is refused with
`format_selection_increment_invalid:.config/checks/format-selection/policy.toml`. Under the
installed runtime `markdown-lint`, `source-format` and `ethos lane format --check` therefore
refuse every tree of ETHOS, the accepted head included, so ETHOS's own lanes must run from source.
The `staged-text-installed-policy` Change repaired the commit hook alone and left the other
readers to their own Change; the documentation plan needs them repaired before its later steps.

## What Changes

- Every reader of the format policy selects the policy that governs the repository: the
  repository's own file when its package manifest names the running product and it holds that
  file, else the shipped copy. The rule that tells a tree building the running product
  is the one the gate policy already uses; it moves to one shared owner and both read it.
- An adopter's file at the same path stays an increment of byte-bound carriers, refused as before
  when it declares anything else.
- The source-budget reader names the policy path through the format policy's own constant
  instead of a second copy.
- Add a `repository-governance` requirement that states this, with its scenarios.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: the product's own repository is judged by its own format policy under
  a source runner and an installed runtime alike.

## Impact

The policy selection in `src/ethos/repository/policy/quality/format_selection.py`, the format
policy readers in `src/ethos/adapters/gates/native/inputs.py`,
`src/ethos/adapters/gates/formatting.py` and `src/ethos/adapters/repo/hook/staged_text.py`, the
running-product rule, which moves from `src/ethos/adapters/repo/gate_policy.py` to
`src/ethos/repository/release/identity.py`, the source-budget reader, their regressions, and the
`repository-governance` specification. Adopters see no change. ETHOS's own
lanes can run the format gates and `ethos lane format` from the installed runtime.
