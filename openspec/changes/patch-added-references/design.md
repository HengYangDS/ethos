# Design

## Context

See [the proposal](proposal.md). Three routes write tracked files. An ordinary edit passes a path
prewrite, the commit hook and the full proof, and none of the three refuses a reference that a file
already held. A native apply, such as `lane format`, `lane project` and `lane repair-paradigm`,
hands its patch to the same prewrite, and only there are references judged.

## Goals / Non-Goals

**Goals:**

- A mechanical edit of a page is judged by what it writes.
- A patch cannot bring in a reference that no declaration owns.

**Non-Goals:**

- Admitting unowned references, or dropping them from the proof's report.
- Judging the ordinary edit's references, which is a rule of its own.

## Decisions

- **Only documentation pages are compared with themselves.** A page shows a command and runs none,
  so an old example is no act of the patch. A carrier that runs what it names keeps the old rule:
  whoever edits a pipeline that runs `npm` declares who owns `npm`. Alternative: every file. Tried
  first and rejected, because a patch could then change the very line that runs an undeclared tool.
- **A line that the patch writes answers for what it names.** Leaving alone means the line, not the
  page: whoever rewrites the line that runs `docker` on a page is asked who owns `docker`. A
  reference counts as named once each of its words stands in the written lines, which errs on the
  side of asking. Alternative: compare the page's sets of references alone. Written first, and
  rejected after a review: an edited command passed unread.
- **Each page is compared with itself at the baseline.** The observer reads the baseline text of
  the page with the same reader and takes its references out. Alternative: subtract what any
  patched page showed. Rejected, because a patch could then copy an unowned reference from one page
  to another.
- **The old rule gives way for pages.** Its purpose was that latent gaps close as files are
  touched. For pages it reached the native applies alone, which touch them for another reason and
  cannot declare an owner. Alternative: tell the repository to declare an owner first. Rejected:
  the declaration then says that the repository uses `pip`, which three old release notes do not
  make true.

## Risks / Trade-offs

- [A latent gap stays longer, since no patch refuses it] → Every full proof of an adopter lists it
  with its file, and a later rule may make the proof block, as `reference-grammar-owners` foresaw.
