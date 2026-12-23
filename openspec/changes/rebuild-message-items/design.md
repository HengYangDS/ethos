## Context

See proposal.md for the motivation. `scanned_lines` returns a message without its declared trailers
and closing paragraph. The scan reads it to find items, and `transformed` joins it into the rebuilt
text. It cuts the paragraph's text and leaves its line break, and it drops a trailer's line only, so
every blank line around either one stays. `bind` adds `rebuild_original_marker` when any original
text holds a marker, whatever the record declares.

## Goals / Non-Goals

- Goals: one rule for the space that a removed item leaves; a marker that means a declared item is
  no obstacle.
- Non-Goals: the apply; any change to counting, to witnesses or to the record's fields.

## Decisions

### D1. The blank lines above go only when nothing kept needs them

A run of removed lines takes the blank lines above it when a blank line or the message's end
follows. That covers the three places where an item stands:

- At the end, the message closes on its last kept line.
- Between two kept paragraphs, the one separation that is left is the blank line below.
- First in a block with a kept trailer below it, no blank line follows, so the one above stays. Git
  reads a trailer block only after a blank line, so removing it would turn the kept trailer into
  body text.

Two simpler rules were rejected. Stripping only the message's end leaves a double blank line before
a kept trailer. Always taking the blank line above breaks the third case.

### D2. The rule lives in the shared reader

`scanned_lines` stays the one owner of what a message is without its items. The scan reads line by
line and a blank line holds no item, so its results do not change. A second reader for the transform
alone was rejected, since the two could then disagree on what was removed.

### D3. A marker is accepted by the digest that it writes

A marker is the 64 hex digits of an entry's digest, split in two. The check compares those digits
with the digests of the record's spans, hosts and paths, the kinds that a marker stands for. The
rebuilt text would hold exactly this marker for that item, so the original already reads as the
image does. Accepting every well-formed marker was rejected: one that no entry keys may come from
another key or name an item that the record forgot. A marker with a hexadecimal digit or a dot right
before it still refuses, since a redaction writes a marker whole and what stands there is unknown.

### D4. The record keeps version 1

Version 1 freezes how occurrences are counted, how witnesses resolve and what each digest hashes.
None of the three changes here. No history has been rebuilt with ETHOS, since it has no apply, so no
earlier result differs from a new one.

### D5. A paragraph is found by whole lines

The paragraph was cut at the last place where its text stands. A kept trailer that cites that text
would have lost it there, and the paragraph would have stayed. The reader now compares whole lines.

## Risks / Trade-offs

- [A message that holds nothing but declared items becomes empty] → The transform returns empty
  text. No such message is known; the apply decides whether to refuse it.
- [Blank lines that an author left after the last item go too] → Git strips them from every message
  that it cleans up, and they separate nothing.
