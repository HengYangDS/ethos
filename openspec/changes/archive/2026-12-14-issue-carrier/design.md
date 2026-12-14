# Design

## Context

See proposal.md, Why. The owner chose git-bug 0.12.0 on 2026-12-09 after a local trial and a test
on both Forges (`build/runtime/work/beta-13/drafts/known-defect-carrier/research-20261209/`); the
committee's carrier design is
`build/runtime/work/beta-14/drafts/native-depth-20261209/b3-issue-carrier-admission.md`, which this
Change narrows to the push admission. A cold reader's trace of the code (2026-12-14) corrected the
first draft of this design; the facts below are from that trace and from git-bug 0.12.0's source.

What git-bug writes (`entity/dag/operation_pack.go`, `entities/identity/identity.go` at `v0.12.0`):

- One ref per issue, `refs/bugs/<id>`, and one per author, `refs/identities/<id>`; an id is the
  SHA-256 of the first operation data, 64 lowercase hex.
- An issue's commit tree holds the blobs `ops`, `version-<n>`, `edit-clock-<n>` and, on creation,
  `create-clock-<n>`, and a tree `extra` of blobs when an operation carries files. An author's
  commit tree holds the one blob `version`; git-bug's own reader rejects any other identity tree.
- Commits have an empty message and are signed only when the author has a signing key; no branch
  reaches them, and no Change owns them.

What ETHOS does with a plain `git push` of them today:

- `publication_ref_role` returns `("unknown", "other", False)` for any ref outside branches and
  tags.
- `push_admission_report` (the `pre-push` hook, and ETHOS's publication for each target) sends a
  deletion to the proposal retirement, which admits only proposals and legacy role refs; otherwise
  it judges the ref, then the commit range, then the ref again. A creation is refused for its
  unknown role and for its missing baseline.
- `ref_update_admission_report` (the `ethos hook ref-update` command) treats a deletion as a range
  with no commits and reads its policy at the remote head; its caller reads the report's `role`,
  `policy_ref`, `proposed_commit` and `next_action`.
- "A push refuses the protected peer identity it adds" scans the commits a push adds, under the mode
  of the trusted commit's profile.
- `git-bug push` meets neither entry: its transport does not run the hook. The
  `reference-transaction` hook governs `refs/heads/*` and `refs/tags/*` only, so local writes of
  the carrier pass already.

## Goals / Non-Goals

**Goals:**

- One place names the issue-data kind, its ref names and its tree shape.
- A plain push of carrier data passes both entries with one report; anything else under those
  namespaces is refused.
- No verdict moves from admitted to blocked.

**Non-Goals:**

- Reading the carrier's operation format. ETHOS judges the shape it can judge fully (names and
  object kinds in each tree) and the text it already scans (protected peer identities); it does not
  parse `ops`.
- Pushing issue data from ETHOS, a Forge bridge, a rebuild that keeps issue refs, migrating
  `defects/`.

## Decisions

### 1. Issue data is a kind of its own, not a publishable role

`contracts/branch/roles.py` declares `ROLE_ISSUE_DATA = "issue_data"` and the two namespaces, and
`publication_ref_role` returns `("issue_data", ROLE_ISSUE_DATA, False)` for `<namespace><64-hex>`.
The third value stays `False` because every caller reads it as "ETHOS may publish this":

| Caller | Effect of the new kind |
| --- | --- |
| `repository/release/publication.py:79`, a source branch's target | none; builds `refs/heads/` only |
| `repository/release/publication.py:152`, a publish request's admission | same refusal; its gap reads `publication_ref_unavailable:issue_data:issue_data:<ref>` |
| `adapters/admission/publication.py:166`, the push judgement | unreached for issue data (Decision 2) |
| `adapters/repo/release.py:142`, a declared release tag | none; `False` |
| `adapters/repo/commit/integration.py:475`, a commit range's baseline | none; reached for tags only |
| `adapters/repo/commit/rebuild/readiness.py:210`, a kept ref | none; a kept issue ref stays unpublishable |
| `adapters/mutation/publication/retirement.py:294`, a retirement's role | unreached for issue data (Decision 2); it would refuse as today |

The committee draft returned `True` and relied on `PublicationUpdate.target_ref`'s pattern to keep
publication away; that makes the release-tag check and rebuild readiness answer yes for an issue
ref behind one contract pattern. ETHOS's publication refuses an issue target through its request's
ref admission (`publication_ref_unavailable`), which `publication_admission_gaps` keeps beside each
peer's push report, so an issue report that passes never admits a publication; its effect leases
only declared updates, so execution never meets one.

### 2. Both push entries route issue data first, to one judgement

`issue_data_admission(repo, target_ref, pushed_head, remote_head, remote_name)` in its own module,
`adapters/admission/issue_data.py`, beside `peer_identity_push.py`, returns `None` for any ref
outside the kind and otherwise a report with the keys both callers read: `verdict`, `state`,
`required_gaps`, `decision`, `ref_kind` and `role` (`issue_data`), `target_ref`, `policy_ref` (the
accepted branch's head), `proposed_commit`, `next_action`, and no commit range.
`push_admission_report` calls it before its deletion branch and adds `hook`, and
`ref_update_admission_report` calls it before its range, so the two entries give one verdict. The
module keeps `publication.py` under the file ceiling: the two calls take five lines, and the two
verdict-to-state chains there became one lookup each. It refuses, in this order:

1. a deletion, `issue_data_deletion_refused:<ref>`;
2. a remote outside the declared peers, with the topology's own gap;
3. a new value that does not descend from the peer's current one,
   `issue_data_rewrite_refused:<ref>`;
4. an added commit whose tree is not the carrier's shape (Decision 3),
   `issue_data_shape_refused:<ref>:<commit>`;
5. a clone whose accepted branch cannot be resolved, or whose profile at that branch cannot
   answer, `issue_data_policy_unread:<ref>`;
6. a protected peer identity in what the push adds, through `peer_identity_push_gaps` with the mode
   read at the accepted branch's head, since a carrier commit has no profile of its own.

Step 5 is the review's first finding: without it the identity mode would be unread and the scan
would silently pass, which is the one content check these refs get from the branch rules. Both
routes by which the mode goes unread take it — an absent branch and a profile there that cannot be
read — so the same fact does not block on one route and pass on the other. Step 6
reads the network advertisement and ignores a `tracking` request: no remote-tracking ref exists
for these namespaces, so a tracking read would rescan the history the peer already holds and
refuse a commit that is already disclosed. The report carries `state` in the push entry's
vocabulary (`admitted`), and the ref-update entry rewrites it to its own (`observed`).

The added commits are those `rev-list <pushed> ^<peer's current value>` reads, bounded like the
identity scan; a creation reads the whole chain, which is the issue's own history.

Alternative rejected: admit the kind and exempt it check by check inside the commit-range admission.
One fact would spread over the signature, message and baseline rules.

Alternative rejected: refuse by name. The carrier's transport bypasses the hook, so a refusal is a
rule its main writer never meets.

What already exists (surveyed 2026-12-14 with `tool-survey`): no installed tool or Skill admits a
push of git-bug data, and git-bug 0.12.0 validates nothing on push; its reader skips unknown
entries. Git's own `pre-push` hook, which ETHOS already owns, is the only place a plain push meets.

### 3. The shape is git-bug's own write, stated once

The allowed tree is one row of a table in `contracts/branch/roles.py`, keyed by the namespace, so
a namespace cannot be half declared: for `refs/bugs/`, blobs named `ops`, `version-<n>`,
`edit-clock-<n>`, `create-clock-<n>`, a tree `extra` holding only blobs, and the mandatory `ops`
and `version-<n>`; for `refs/identities/`, exactly the blob `version`. An empty tree or one
without its mandatory entry is refused rather than admitted by a whitelist alone. ETHOS reads it
with one `git ls-tree` per added commit and judges names and object kinds only. It is stricter
than git-bug's reader, which ignores unknown entries, so it admits exactly what git-bug writes and
nothing that would carry other content past the branch rules.

### 4. Deletion and rewrite stay refused

A carrier sync needs creation and fast-forward only: git-bug merges concurrent edits into a commit
that descends from both sides. A deletion or a forced rewrite is the one way a plain push loses
issue history. Removing a leaked issue from a peer stays a person's act on that Forge.

## Risks / Trade-offs

- [Issue text holds a private address or a secret] → A plain push is scanned for protected peer
  identities like a branch push; other content is not judged, as for branches. `git-bug push`
  bypasses the hook, so every Forge push of issue data is asked of the owner first (his standing
  rule for Forge writes).
- [git-bug changes its tree in a later format] → The shape refusal names the commit; the table is
  updated with the supply move that adopts the new git-bug, read from its source.
- [The freeze] → DR-0029 lets a narrowing pass until 0.2.0. Verdicts move only from blocked to
  admitted, and only for carrier-shaped data; every refusal this Change names refuses something
  refused today. It enters the 2026-12-17 cut only if the full proof shows no new gap and the
  publication tests keep every branch and tag verdict; otherwise it lands after 0.2.0. The reading
  is the release lead's, not a ruling.
- [A history rebuild in a repository with issue data] → readiness admits only `retire` for an issue
  ref; the rebuild that keeps them is a later Change.

## Migration Plan

Nothing migrates. A governed repository receives the kind with its next ETHOS supply update and
writes no file. Rollback is a revert; a plain push of issue data is then refused again, and local
use of git-bug is unaffected either way.
