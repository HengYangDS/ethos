## MODIFIED Requirements

### Requirement: Bounded accepted signature replacement

ETHOS SHALL admit replacement only from the current accepted policy, explicit authorization, exact
selected corrections with verified originals, trusted signed replacements, selected ref
coordinates and clean linked worktrees. Each effect SHALL recheck its own preconditions. Existing
effect evidence SHALL support recovery without becoming reusable authorization.

#### Scenario: Select only required local refs

- **WHEN** current policy identifies the accepted ref and coupled local projections
- **THEN** the plan binds every selected ref to its observed old and desired OID
- **AND** independent release, topic and remote refs remain unchanged
- **AND** an unrelated candidate OID is neither overwritten nor silently included

#### Scenario: Trust and payload are independent conditions

- **WHEN** a replacement has a trusted signature but different preserved bytes
- **THEN** repair rejects it
- **AND** an equal payload with an untrusted signature is also rejected

#### Scenario: Drift blocks the next effect

- **WHEN** a bound ref, policy, trust input, index or linked worktree has changed
- **THEN** the next affected mutation is rejected with the precise coordinate
- **AND** already observed effects remain accurately reported

#### Scenario: Partial worktree synchronization recovers safely

- **WHEN** selected refs moved but one linked worktree could not synchronize
- **THEN** the result identifies completed and remaining effects
- **AND** recovery re-observes refs and worktrees before continuing
- **AND** unrelated content and refs remain unchanged

### Requirement: A rebuild record declares every ref and each peer's state

The record's `[refs]` SHALL declare every local ref outside the allowlist with its disposition, its
local old value and, per peer, its expected state: that value, a declared peer value or `absent`.
The dispositions SHALL be `rebuild` for branches, `retag` for annotated tags, `retire` for any ref
and `keep` for a ref that is not affected. A ref SHALL be affected when any object it reaches, its
own tag object included, holds a declared item or trailer.

#### Scenario: Every ref and each peer's state is declared

- **WHEN** an adopter lands a record for a repository whose peers hold some refs at other values or
  not at all
- **THEN** `[refs]` declares every local ref outside the allowlist with its disposition and local
  old value, and each peer's state as that value, a declared peer value or `absent`
- **AND** dev, main and candidate/dev are declared `at old`, since the record lands in `old` itself

#### Scenario: Allowlisted refs need no declaration

- **WHEN** the repository holds `refs/ethos/attestations-set`, the declared refs' remote-tracking
  refs, a `refs/remotes/<peer>/HEAD` that resolves to one of them, or a remote-tracking ref that
  holds a declared peer value
- **THEN** `[refs]` does not declare them, and every other local ref is declared

#### Scenario: A disposition with nothing to rewrite

- **WHEN** a `rebuild` or `retag` ref reaches no affected object
- **THEN** readiness refuses by a fixed gap
- **AND** a `retire` or a `keep` of such a ref is admitted

#### Scenario: A ref is affected through its own tag object

- **WHEN** a tag object's own message holds a declared item or trailer while its target is
  unaffected
- **THEN** the tag is affected, and readiness refuses its `keep` by a fixed gap
- **AND** readiness refuses its `retag` by a fixed gap that names the ref and points to `retire`,
  since a re-tag needs a mapped target

#### Scenario: A ref outside branches and tags can only retire

- **WHEN** the record declares a ref outside `refs/heads/` and `refs/tags/` that the allowlist does
  not cover, such as `refs/notes/*`, `refs/replace/*`, `refs/stash` or `refs/prefetch/*`
- **THEN** readiness admits only `retire` for it, and refuses any other disposition by a fixed gap

#### Scenario: A tag of a tag cannot be re-tagged

- **WHEN** a `retag` ref's tag object targets another tag object
- **THEN** readiness refuses by a fixed gap that names the ref and points to `retire`, since a
  re-tag re-creates one level on the peeled commit

#### Scenario: A lightweight tag can only retire

- **WHEN** the record declares a lightweight tag
- **THEN** only `retire` is admitted for it, since `retag` re-creates annotated tags and ETHOS
  publishes no lightweight tag

### Requirement: Rebuild reports carry no identity

No output, record, plan, cache file, next action or failure report of a rebuild SHALL hold a
declared item. Its failure reports SHALL drop stdout and stderr, and no Git argument it runs SHALL
carry a literal.

#### Scenario: Reports and arguments hold no value

- **WHEN** readiness, the apply, a rollback or a reader reports, records, caches, plans a
  next action or fails
- **THEN** none of them holds a declared item, a failure report holds no stdout or stderr, and no
  Git argument it ran carried a literal

## REMOVED Requirements

### Requirement: Rebuild transform entries declare items by keyed digest

**Reason**: "A rebuild record keys each item that the transform replaces" takes its place. It says
what the transform refuses in headers, paths and gitlinks, and which tokens it reads as an ID. The
rule that the tree at `old` holds no item goes: the rebuild rewrites that tree like every other and
moves its worktrees with it.

**Migration**: None. A version 1 record keeps its fields and its meaning.

## ADDED Requirements

### Requirement: A rebuild record keys each item that the transform replaces

The record's `[transform]` SHALL declare the trailers and exact, owner-confirmed closing message
paragraphs to remove; hosts, paths and ports, each with a witness; typed spans; IDs with contexts
from the shared named set; and `retain` prefixes. Every entry but a `retain` prefix SHALL be a keyed
64-hex digest with its discovered `count`; a `retain` prefix SHALL be clear public text with no
count. The transform SHALL refuse what it cannot replace, rename nothing and keep every identity
header.

#### Scenario: An entry the record cannot hold refuses

- **WHEN** the record holds a free string, a host outside the pattern, a one-segment path, an ID
  without a context or with an unknown or twice-named context, or an entry whose `count` differs
  from the count readiness discovers; a witness is misplaced, its object reached by no declared old
  value or its result's HMAC under the supplied key unequal to its entry's digest; or an original
  already holds a marker
- **THEN** readiness and the apply refuse by a fixed gap that repeats no value, and nothing is
  written

#### Scenario: A witness names one scan result

- **WHEN** a host, path or port entry carries its witness in the landed record blob
- **THEN** the witness `{ object, path, n }` names the `n`-th result, counting from 1, that the
  shared scan attributes to the entry in a commit's or a tag's message, without `path`, or in the
  blob at `path` in a commit's tree
- **AND** no witness names a blob or a tree by its own ID, and the landing commit that lands the
  record blob signs every witness

#### Scenario: The public peer's path bounds declared paths

- **WHEN** a declared path entry's digest equals the `path` image of the public path, or of one of
  its segment-boundary prefixes, of the declared public-distribution peer, or that peer cannot be
  resolved
- **THEN** readiness refuses by a fixed gap

#### Scenario: A host outside the pattern refuses

- **WHEN** a declared host's bytes, placed after `//`, do not match the paradigm's private-address
  pattern, and it is neither a former Go module host tied as an import path's first element nor a
  host that the local peer feed protects
- **THEN** readiness refuses by a fixed gap
- **AND** a former Go module host tied so, or a host that the feed protects, is admitted

#### Scenario: A protected path is tied to its peer

- **WHEN** a declared path of two or more segments, counted after decoding, follows no declared
  host, port or scp colon as a leading prefix and is the full path of no merge-request citation
- **THEN** readiness refuses it as untied by a fixed gap
- **AND** a tied path's lone occurrences elsewhere take its marker

#### Scenario: An ID is replaced only inside its named contexts

- **WHEN** an ID entry is digits only, tied by one `CI_PROJECT_ID=<ID>` occurrence, and names its
  contexts from the shared grammar's named context set, its value a digest
- **THEN** the transform replaces that ID inside those contexts and nowhere else

#### Scenario: Each entry carries its discovered count

- **WHEN** readiness counts the results that the shared scan attributes to each entry over every
  distinct object that the declared old values reach, each object once
- **THEN** it reports each entry's count by the entry's index, never by value, for the owner to
  write as that entry's `count`
- **AND** a later readiness or the apply refuses by a fixed gap when a discovered count differs from
  an entry's `count`

#### Scenario: A retained prefix keeps only public path bytes

- **WHEN** a declared host, port or scp colon is followed by a clear `retain` prefix
- **THEN** the host is still replaced, the prefix's bytes stay, and the rest of the span is still
  scanned
- **AND** only readiness and the apply evaluate the retain set, and no reader needs it
- **AND** the prefix carries no `count`; readiness reports its occurrence total by the prefix's
  index for the owner's review

#### Scenario: A retain prefix that could hide identity refuses

- **WHEN** a `retain` prefix is one segment or `/`, contains a declared item, matches the
  private-address pattern, or never follows a declared item
- **THEN** readiness refuses by a fixed gap

#### Scenario: What the transform keeps as it stands holds nothing to change

- **WHEN** a commit or tag header, `author`, `committer`, `tagger` and `mergetag` included, or a
  whole path in a tree holds a declared item; a path or a tag's name holds the ID of a rewritten
  commit or tag, or a gitlink names one; or an object to rewrite is one that Git no longer writes,
  such as a tree with an old mode, a message with a zero byte or a tag without a tagger
- **THEN** readiness refuses by a fixed gap, since the transform rewrites no header, renames
  nothing and maps no gitlink
- **AND** the gap names the commit or tag where that repeats no value

#### Scenario: Declared message items leave the message

- **WHEN** a commit message carries a declared trailer or ends with a declared closing paragraph
- **THEN** the rebuilt message drops that trailer or paragraph, and no undeclared byte of it changes
- **AND** a declared trailer that stands above the last block of a message that stays, where Git
  reads none, refuses by a fixed gap

#### Scenario: One Go string gets one replacement

- **WHEN** a declared item occurs in identical Go strings across the files of one commit
- **THEN** each identical string gets the same one replacement, so module files, imports and link
  flags agree

#### Scenario: A file the transform cannot keep refuses

- **WHEN** a blob with zero bytes holds a declared item, also as UTF-16 or UTF-32; a TOML, YAML or
  JSON file that parsed no longer would, or would hold other value types in its places, with a
  stand-in for each new ID; or a planned text still holds an item or changed by more than a rebuild
  may
- **THEN** the rebuild refuses by a fixed gap before any ref moves

#### Scenario: Followed digests move with their file

- **WHEN** a rebuilt blob holds the SHA-256 of a file whose bytes the transform changed
- **THEN** the transform rewrites that digest to the changed file's SHA-256, round after round until
  none moves, through the shared redaction's digest following

#### Scenario: A quoted original ID is mapped to its image

- **WHEN** a commit message, a tag message or a blob holds a hex token of 7 characters or more, in
  either case and bounded by non-hex characters or by an encoded or escaped character before it,
  that prefixes exactly one original commit's or tag's ID, and that object is rewritten
- **THEN** the transform replaces it with the rebuilt object's ID at the same length and case
- **AND** a 64-character token that is a file's digest is followed as one
- **AND** a token of decimal digits alone is mapped in a message and in a file whose names are all
  Markdown or reStructuredText, and stays in every other file and in a kept ref's files, where it
  may be a number
- **AND** readiness names each such token with a commit or tag that holds it, how many texts hold it
  and whether it stays, since a person can tell an ID from a number

#### Scenario: An ambiguous or early quote refuses

- **WHEN** a quoted token prefixes two originals of which one is rewritten, retired and kept objects
  included, or two quotes close one cycle that Git's own links do not settle
- **THEN** readiness refuses by a fixed gap

### Requirement: A rebuild moves every declared ref in one transaction

The apply SHALL run locally, after readiness passes and the key matches every witness and count.
It SHALL write and sign the rebuilt commits and tag objects before any ref moves, then move every
`rebuild` branch and `retag` tag and remove every `retire` ref in one recorded transaction. A
later run SHALL continue a recorded attempt and SHALL NOT sign an object twice.

#### Scenario: Tags move with the branches

- **WHEN** the apply runs for a record with `rebuild`, `retag` and `retire` refs
- **THEN** one transaction moves each branch to its rebuilt commit and each tag to a new signed
  tag object, and removes each retired ref
- **AND** a new tag keeps its name and tagger byte for byte, targets the image of its original
  target, and carries the transformed message without the original's signature

#### Scenario: Quotes of rewritten objects follow

- **WHEN** a message or a file quotes the ID of a rewritten commit or tag, also of a commit on a
  parallel line that Git lists later
- **THEN** the rebuilt text quotes the image's ID at the same length
- **AND** a token that matches only an object that depends on the quoting one is kept and counted

#### Scenario: An item in a binary file refuses

- **WHEN** a file that holds a zero byte holds a declared item
- **THEN** readiness refuses by a fixed gap, and no hex run in such a file is read as a quote

#### Scenario: A merge embeds a signed tag

- **WHEN** a commit to rewrite carries a `mergetag` header, which holds a whole tag object with its
  target and its signature
- **THEN** readiness refuses by a fixed gap, since that copy could be neither mapped nor kept

#### Scenario: A kept ref quotes a rewritten object

- **WHEN** a ref declared `keep` reaches a text that quotes the ID of a rewritten commit or tag
- **THEN** readiness refuses its `keep`, since the kept text would name an object that is gone

#### Scenario: An interrupted apply continues

- **WHEN** an apply stopped after its attempt was recorded, before or after its refs moved
- **THEN** the next run continues from the recorded attempt instead of readiness
- **AND** it reuses every object that the stopped run signed

#### Scenario: A tag's own profile does not decide

- **WHEN** a moved, retired or restored tag holds a repository profile that today's reader refuses
  or that names another identity
- **THEN** the effect reads the repository's identity from the resulting accepted head alone

### Requirement: A rebuilt history holds no declared or discovered identity

Before any ref moves, the apply SHALL prove that nothing reachable from a rebuilt, re-created or
kept ref holds a declared item, a discovered span that no entry declares or retains, a
private-address match in a text, a header or a path, or the ID of a rewritten commit or tag outside
the record, except a match that it kept and counted. A repository that borrows objects from another
store SHALL refuse, so that every such ref is complete in the main object store alone.

#### Scenario: A failed proof moves nothing

- **WHEN** one of these properties does not hold for the rebuilt objects
- **THEN** the apply refuses by a fixed gap and no ref moves

### Requirement: Rebuild originals live in an owner-only side repository

The apply SHALL keep the originals in `<common>/ethos/rebuild/<id>/originals.git`, readable by the
owner only, without hooks, remotes or alternates either way, each declared old value under its own
ref. A reader SHALL attach it to one read-only Git process. ETHOS SHALL NOT delete it, and SHALL
say that originals are held locally while it exists.

#### Scenario: A wrong key leaves nothing behind

- **WHEN** the key does not match every witness and count
- **THEN** the apply refuses before any record or side repository exists

#### Scenario: The originals outlive garbage collection

- **WHEN** the owner runs `git reflog expire --expire=now --all` and `git gc --prune=now`
- **THEN** every declared old value stays readable from the side repository

#### Scenario: A broken side repository is no backup

- **WHEN** the place of the originals holds an empty or damaged directory, or one of the old values
  lost its object
- **THEN** the apply, a rollback and every reader answer `unknown` with `rebuild_originals_missing`,
  and no ref moves

### Requirement: Readers verify a rebuild without the key

Every reader of a repair SHALL read a completed rebuild through one owner, as pairs of rewritten
objects and an old and a new value for each ref. That owner SHALL verify the record's binding, both
signed records, and that each commit, tree and text differs only as a rebuild may change it. It
SHALL answer `unknown` without the originals.

#### Scenario: A kept verdict is not taken alone

- **WHEN** a reader takes the verdict that an earlier process kept for the same result
- **THEN** it still verifies the accepted head's signature and the presence of every old value
- **AND** a verdict that cannot be read counts as none

#### Scenario: A reader follows its own ref

- **WHEN** a reader asks for the original of a rebuilt branch, tag or commit
- **THEN** it receives that ref's or object's own pair, also off the accepted line

#### Scenario: A stale lane brings an original back

- **WHEN** a pushed or integrated range introduces an original commit that a rebuild replaced
- **THEN** admission refuses it with `commit_range_superseded_history:<commit>`

#### Scenario: An undeclared difference refuses

- **WHEN** a rebuilt commit differs from its original in a parent, author, committer or date; a tree
  in an entry, a name or a mode; a file in a line, other than by a marker, a number, a mapped ID or
  a followed digest; or a message in more than that and the loss of whole lines
- **THEN** verification refuses by a fixed gap
- **AND** which lines a message lost is proven by the key at the apply, not by a later reader

### Requirement: A rebuild is undone by the inverse of its transaction

`--rollback` SHALL restore every declared old value in one recorded transaction, from the side
repository. It SHALL require every ref at its rebuilt value and every peer in the state that the
record declares. A rebuild that was undone SHALL read as not applied and SHALL NOT be applied
again under the same `id`.

#### Scenario: New work closes the way back

- **WHEN** a declared ref has left its rebuilt value
- **THEN** the rollback refuses and names the ref

#### Scenario: The new project stands at the old address

- **WHEN** a peer holds another state than the record declares, as a re-created project does
- **THEN** the rollback refuses and names the ref and the peer

#### Scenario: An undone rebuild stays undone

- **WHEN** a rebuild was rolled back and the rebuilt objects are gone
- **THEN** its records and the rollback's remain, and every reader still reads it as not applied
