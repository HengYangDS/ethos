# Design

## Context

See proposal.md, Why. The owner chose git-bug 0.12.0 on 2026-12-09 after a local trial and a test
on both Forges (`build/runtime/work/beta-13/drafts/known-defect-carrier/research-20261209/`); the
committee's carrier design for governed repositories is
`build/runtime/work/beta-14/drafts/native-depth-20261209/b3-issue-carrier-admission.md`, which this
Change narrows to the push admission.

What git-bug writes, read from a scratch repository on 2026-12-14: one ref per issue under
`refs/bugs/<64-hex>` and one per author under `refs/identities/<64-hex>`; each points to a chain of
unsigned commits with an empty message, the first with no parent, whose trees hold only operation
blobs (`ops`, `version-4`, `create-clock-<n>`, `edit-clock-<n>`). These objects are the carrier's
operation log, not repository history: no branch reaches them, and no Change owns them.

What ETHOS does with them today:

- `publication_ref_role` resolves branches and tags and returns `("unknown", "other", False)` for
  any other ref.
- Both push entries, `push_admission_report` (the `pre-push` hook, and ETHOS's own publication
  for each target) and `ref_update_admission_report` (the `ethos hook ref-update` command), run the
  commit-range admission on the pushed objects and then the ref judgement; a pushed issue ref is
  refused twice, for its unknown role and for commits that carry no signature, no baseline and no
  Change.
- A deletion goes to the proposal retirement, which refuses any ref that is not a proposal.
- `git-bug push` never meets either entry: its transport does not run the hook (trial, 15:2x).
- The `reference-transaction` hook governs `refs/heads/*` and `refs/tags/*` only, so local writes
  of the carrier already pass.

## Goals / Non-Goals

**Goals:**

- One place names the two namespaces, and every caller reads the kind from there.
- A plain `git push` of an issue creation or fast-forward passes both entries with the same report.
- No branch or tag verdict changes.

**Non-Goals:**

- Judging the content of issue data. ETHOS does not read the carrier's operation format, so it
  cannot judge it fully; what it cannot judge it leaves to the writer and to Git.
- Pushing issue data from ETHOS, a Forge bridge, a rebuild that keeps issue refs, and migrating
  `defects/`.

## Decisions

### 1. Issue data is a kind of its own, not a publishable role

`publication_ref_role` returns `("issue_data", ROLE_ISSUE_DATA, False)` for the two prefixes, with
`ROLE_ISSUE_DATA = "issue_data"` beside the other roles in `contracts/branch/roles.py`. Its third
value stays `False` because that value means "ETHOS may publish this", and ETHOS never does.

The committee draft returned `True` and relied on `PublicationUpdate.target_ref`'s pattern to keep
publication away from the refs. That would make every caller of the resolver's third value wrong
in a way one contract pattern hides: `declared_release_tag` would answer yes for an issue ref, and
rebuild readiness would call an issue ref publishable. With `False`, the publish request
(`repository/release/publication.py`), the release-tag check, the commit-range baseline and rebuild
readiness keep their verdicts unchanged, and the publication's lease set can never hold an issue
ref (proposal, What Changes, third item).

### 2. The two push entries route issue data before any commit judgement

One function, `issue_data_admission(root, target_ref, pushed_head, remote_head, remote_name)` in
`adapters/admission/publication.py`, returns `None` for any other ref and a complete report for an
issue ref. `push_admission_report` and `ref_update_admission_report` call it first and return its
report when it gives one, so the two entries cannot disagree. It admits when the remote is a
declared peer, read through the topology that branches use, the new value is a commit, and the
peer's current value is absent or an ancestor of it; it refuses a deletion with
`issue_data_deletion_refused:<ref>`, a non-descendant with `issue_data_rewrite_refused:<ref>`, and
an undeclared remote with the topology's own gap. The report carries `ref_kind: issue_data` and no
commit range. ETHOS's own publication reaches the first entry only with branch and tag targets, so
the routing never runs for it.

Alternative rejected: admit the role and let the commit-range admission judge the objects. The
carrier's commits are unsigned by the owner's decision of 2026-12-09 14:5x (its data commits under
these refs need no signature; branches and tags keep theirs), have no message and no baseline, so
every check there would refuse them; exempting them check by check would spread one fact over
several modules.

Alternative rejected: refuse by name. The carrier's own transport bypasses the hook, so a refusal is
a rule its main writer never meets.

### 3. Deletion and rewrite stay refused

A creation or a fast-forward is all that a carrier sync needs: git-bug merges concurrent edits into
a new commit that descends from both sides. A deletion or a forced rewrite is the one way a plain
push loses issue history, so the refusal stays, now under its own gap code instead of the proposal
retirement's. Opening them later is one condition in the function.

## Risks / Trade-offs

- [Issue text holds a private address or a secret, and a plain push carries it] → ETHOS does not
  judge issue content in either case, since `git-bug push` already bypasses the hook. Every Forge
  push of issue data is asked of the owner before it happens (his standing rule for Forge writes),
  so nothing leaves the host without his word.
- [The freeze] → DR-0029 lets a narrowing pass until 0.2.0. This Change narrows one refusal and adds
  none, so it may enter the 2026-12-17 cut if two readings hold on its head: the publication suite
  returns the same verdict for every branch and tag case as on accepted dev, and the full proof
  shows no new gap. Otherwise it lands after 0.2.0. The reading is the release lead's, not a ruling.
- [A second carrier uses other namespaces] → The prefixes live in one constant; a new carrier is one
  declaration there and one test.

## Migration Plan

Nothing migrates. A governed repository receives the kind with its next ETHOS supply update and
writes no file. Rollback is a revert of the Change; issue refs then return to being unknown and a
plain push of one is refused again, while local use of git-bug is unaffected either way.
