## MODIFIED Requirements

### Requirement: Rebuild transform entries declare items by keyed digest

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
  already holds a marker that no declared span, host or path entry keys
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

#### Scenario: A declared item in a header or a tree entry name refuses

- **WHEN** any commit or tag header, `author`, `committer`, `tagger` and `mergetag` included, or a
  tree entry name of an object that a declared ref reaches holds a declared item
- **THEN** readiness refuses by a fixed gap, since the transform rewrites no header and renames
  nothing

#### Scenario: An original holds a declared item's marker

- **WHEN** an original holds the marker that a declared span, host or path entry keys
- **THEN** readiness accepts it, and the rebuilt text keeps it as it stands

#### Scenario: Declared message items leave the message

- **WHEN** a commit message carries a declared trailer or ends with a declared closing paragraph
- **THEN** the rebuilt message drops that trailer or paragraph with its line break, and with the
  blank lines above it when a blank line or the message's end follows
- **AND** no other undeclared byte of it changes

#### Scenario: A message ended with a declared item

- **WHEN** nothing but blank lines follows the last declared item that the rebuild removes
- **THEN** the rebuilt message ends with its last kept line and one line break

#### Scenario: A kept trailer follows a removed one

- **WHEN** a removed trailer is the first of its block and a kept trailer follows it
- **THEN** the blank line above the block stays, so Git still reads the kept trailer as one

#### Scenario: One Go string gets one replacement

- **WHEN** a declared item occurs in identical Go strings across the files of one commit
- **THEN** each identical string gets the same one replacement, so module files, imports and link
  flags agree

#### Scenario: A file the transform cannot keep refuses

- **WHEN** a binary blob holds a declared item, or a reparsed TOML, YAML or JSON file would have
  other keys or value types than its original
- **THEN** the rebuild refuses by a fixed gap before any ref moves

#### Scenario: Followed digests move with their file

- **WHEN** a rebuilt blob holds the SHA-256 of a file whose bytes the transform changed
- **THEN** the transform rewrites that digest to the changed file's SHA-256, round after round until
  none moves, through the shared redaction's digest following

#### Scenario: A quoted original ID is mapped to its image

- **WHEN** a commit message, a tag message or a blob holds a hex token of 7 to 40 characters,
  bounded by non-hex characters, that prefixes exactly one rewritten commit's or tag's ID
- **THEN** the transform replaces it with the rebuilt object's ID at the same length
- **AND** a 64-character token is followed as a content digest, and no original ID survives in the
  rebuilt history, signed or not

#### Scenario: An ambiguous or early quote refuses

- **WHEN** a quoted token prefixes two or more rewritten objects, or the apply reaches a quote of an
  object that the topological order has not rewritten yet
- **THEN** readiness refuses the first, and the apply the second, by a fixed gap

#### Scenario: An item remains at old only under an immutable root

- **WHEN** the tree at `old` holds a declared item outside an immutable root
- **THEN** readiness refuses by a fixed gap
