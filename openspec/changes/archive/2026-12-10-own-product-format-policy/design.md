# Design

## Context

See the [proposal](proposal.md). Six places read the format policy from the product's resources:
the authored text selection, the source-budget carrier patterns of the authored source selection,
the format ownership audit and the received paths in `adapters/gates/native/inputs.py`, the
formatter's file selection in `adapters/gates/formatting.py`, and the staged text check in
`adapters/repo/hook/staged_text.py`. `canonical_resource` resolves those resources in the runner's
own checkout under a source runner and in the runtime's package under an installed runtime.
`_carriers` reads the repository's file as an increment unless it is that same path, so only a
source runner that judges its own checkout recognized ETHOS's own policy.

The gate policy already recognizes the product's own repository under any runtime:
`_builds_running_product` in `adapters/repo/gate_policy.py` reads the tree's `pyproject.toml`, at
its tree reference or in the worktree without following a link or leaving the tree, and compares
its project name with the running product's package name; such a tree supplies its own gate data.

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
   them at its tree reference and the format readers from the worktree. It compares the project
   name with the running product's package name, `ethos`, as before. Alternatives: comparing the
   repository's policy bytes with the shipped copy holds only while the runtime was built from the
   same policy, so a lane that edits the policy would still be refused; moving the product's policy
   to a product-only path would make ETHOS an adopter with an empty increment, but would change the
   wheel projection and every reader of the path, and would judge ETHOS's lanes by the runtime's
   older copy instead of their own.
2. **One function names the governing root.** `format_selection.py` gains `governing_root`: the
   tree itself when its manifest names the running product and it holds its own policy file, else
   the shipped resource root. The manifest and the policy file count only as regular files that
   are not links and resolve inside the tree, the checks of the gate policy's worktree read.
   `governing_policy` is that root's policy file. The six readers call one of the two instead of
   `canonical_resource`. `_carriers` keeps its path comparison, which now holds under both runtimes
   for the product's own tree.
3. **The source-budget reader imports the path constant** from `format_selection.py` instead of
   declaring a second copy of the same path.

## Risks / Trade-offs

- [A fork that keeps the package name `ethos` is judged by its own full policy] → That tree builds
  the product, as a source runner already treats it.
- [A source runner that judges another checkout, such as the main checkout's runner on a lane, now
  reads that tree's policy where it refused it] → That tree builds the product; the runner's own
  copy was never the policy of the tree it judged.
- [A tree that names the product but holds no policy file, or a linked one, is judged by the
  shipped policy] → As before this Change; such a tree cannot be the policy's source.
- [The staged text check of a lane now reads the lane's own canonical-text rows instead of the
  shipped rows] → This removes the trade-off that `staged-text-installed-policy` accepted; the
  source-format gate already judged the lane's own rows.
- [The commit hook judges staged blobs by the worktree's policy, not the staged one, so a policy
  edit left unstaged, or a commit through a temporary index, is judged by rows that are not being
  committed] → The proof's source-format gate judges the committed tree; reading the policy from
  the index would give the hook a second policy reader for a case that the proof already closes.
