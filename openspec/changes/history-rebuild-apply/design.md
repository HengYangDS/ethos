## Context

See the proposal for the motivation. DR-0024 decided how a history is rebuilt, and 0.2.0 ships its
first landing: the record, its binding, the shared scan, the peer listing and readiness. DR-0055
(`docs/decisions/dr-0055-a-rebuild-moves-its-tags.md`) refines it for this landing's tag moves and
held originals. Facts that shape this Change:

- Apart from the record, files in the three waiting repositories quote the object IDs of their own
  tags. A new tag's ID must exist before the commit that quotes it is written.
- Old tags hold profiles that today's reader refuses: 15 of aigw-cli's 119 and 28 of
  openai-responses-proxy's 135. The effect executor reads an identity from every old and new
  value.
- The 20 governed repositories record 11 repairs, all with `--corrections`, the last three days
  before this Change. A recorded repair is verified by computing it again.
- `commit/signature.py` measures 489 of the 500 effective lines that a module may hold.

## Goals / Non-Goals

Goals:

- One engine carries out a repair and a rebuild, and one relation answers every reader of either.
- A rebuild can be undone by one command until new work lands on it.

Non-goals:

- Publishing a rebuilt history, the push baselines, the archive transition and marker pairing.
  They are the next Change, and no release ships this one without it.
- Deleting the originals. That needs readers that accept the result record as attested, and is
  designed after the first rebuild has published.
- Writing an author or a committer. A rebuild keeps both.

## Decisions

### D1. The corrections repair stays and the repair of the tip alone goes

`--corrections` changes identities, which a rebuild refuses by DR-0024, and its reader needs its
writer's code. The mode without it has no recorded use, and a `resign` correction does the same
with verified originals.

Replacing the whole path was rejected: the record would need identity entries, and the guarantee
that authors are byte-equal would go. Keeping both modes was rejected: every reader would keep a
branch that nothing uses.

### D2. The apply signs the tags and moves everything at once

The apply writes commits, tags, trees and blobs in one order over parents, targets and quotes. It
signs each new tag object before the commits that quote it. One ref transaction then moves the
branches and tags and removes the retired refs, and its inverse is the rollback.

DR-0024 held each tag's rebuilt commit under a ref and left the tag to a later re-tag. That was
rejected, since the quote of a tag could then not be mapped, and since a rollback would need
several effects. `land --retag` stays for repairs.

An object can quote only what existed before it. A token that matches an object which Git's own
links make from the quoting one is therefore an accident of digits, and it is kept.

A token of decimal digits alone is an ID like any other. About one abbreviated ID in 27 looks like
that, while a given number of 7 digits begins like one of some thousand IDs about once in 60,000
times. All 41 such tokens in the three waiting repositories are real IDs, read in their context on
2026-12-24. They are mapped in messages and prose. In any other file such a token stays, since a
lock file or a table holds thousands of numbers, one hit would break it, and nothing would notice.
Readiness lists each one with a commit or tag that holds it and whether it stays, so that the owner
can judge both. It names no path, since a path could itself hold a declared item.

### D3. Readiness transforms what the apply will write

Readiness computes the content of every affected object with the apply's own transform, up to the
quotes, whose new values depend on signatures. What the transform refuses is refused before
anything is written. Readiness then scans the planned texts again, so an item that Git's trailer
rules or a repeated paragraph would leave refuses there and not after the attempt is recorded.

A header, a path, a gitlink and a tree's modes are never rewritten. Each refuses when it holds what
a rebuild would have to change. None of the three repositories has such a case.

### D4. An effect of a rebuild reads the identity once

For a rebuild's effect, its inverse and every later validation of either, the repository's
identity is read from the resulting accepted head and from no other value. The record binds the
other values by name. Reading each value and exempting some was rejected: a retirement, a move and
a rollback each need another exemption.

### D5. One relation for repairs and rebuilds

A completed repair and a completed rebuild both give the pairs of rewritten objects and an old and
a new value for each ref. The mapping walk takes a judge of one pair: a repair's computes the
expected payload, a rebuild's compares what must be conserved and needs no key. Readers ignore an
application that a later recorded effect reversed.

`conservation.py` follows each pair through its trees. Every entry keeps its mode and name, and
every line of a file is the same but for markers, numbers, mapped IDs and followed digests. A
message may also lose lines. Which lines it had to lose, only the key can tell, and the apply proves
that before it records the result. Readiness asks the same of each planned text, with letters for
the new IDs, so a change that no reader would accept refuses before the attempt is recorded.

Value types are compared with those letters alone. About one new abbreviation in 27 is all digits,
as it was before the rebuild, and a YAML reader then sees a number; that refuses nothing.

Records of a rebuild and of its rollback share the lifetime key `rebuild:<id>`, which has no end.
The `repair:` key ends with the old objects, and a rollback's record that ended so would make the
rebuild look applied.

### D6. The side repository is the bundle's restore

The check of the backup already restores the bundle into a temporary directory. The apply keeps
that restore as the owner-only side repository. A reader attaches it to one read-only Git process.
A verdict is kept for the same result record, trust anchor and version of the rules, since the
record binds the rest. The accepted head's signature and the presence of every old value are checked
each time, so a revoked signer or a damaged side repository is seen in spite of the verdict.

### D7. Existing tools were compared, and none keeps what a rebuild must keep

- `git filter-repo` 2.47.0 removes every signature and every extended header, and re-encodes
  messages. It renames quoted commit IDs in messages only, neither in files nor for tag objects.
- `git fast-import` in Git 2.98 can sign a commit whose signature became invalid. It signs no commit
  that had none, drops the headers that it does not know, and takes a tree as changes to a parent.
- The history repair of this repository rewrites commits, no files or tags. The rebuild reuses its
  signing, recovery and restore.

The rewrite therefore plans with `graphlib`, writes blobs and trees with `git hash-object` in
batches, and signs with the repair's own signer.

## Risks / Trade-offs

- [Time: one signature for each rewritten commit and tag, up to 4,387 in aigw-cli] → measured on a
  copy before the first real run; an interrupted run continues.
- [The tests may not fit their budget] → measured when the slice is complete. Tests that it made
  redundant go first; `land --retag`, which has no recorded use, is the next candidate.
- [The side repository holds what the rebuild removes from history] → owner-only, never a remote,
  and reports say that originals are held locally.

## Migration Plan

A caller that repairs an unsigned tip names it in a corrections file with `{"resign": true}`, a
bundle and a reason. No recorded repair changes. A runtime without this Change reads no rebuild,
so a repository rebuilds only after its pin has moved to the release that carries both Changes.
