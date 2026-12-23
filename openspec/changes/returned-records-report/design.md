## Context

See proposal.md for the motivation. `_index_gaps` in `src/ethos/repository/paradigm/documents.py`
collects the numbers that have a row in the README's table and reports those that have none; it
does not read what a row says. The seven records were removed by `374d49d94` on 2026-08-15 and are
held, unchanged since, at `dbf01234fa195b84088aa6c3d4ec9d53f8c197c0`.

## Goals / Non-Goals

- Goals: a due return is reported in every governed repository; ETHOS has none left.
- Non-Goals: re-deciding a ruling; modernizing a returned record's prose.

## Decisions

### D1. The report reads the sentence that the Docs Registry prescribes

A row is due when its number has no record file and its text holds the registry's own words,
"returns with the engine that reads its status". No version is compared: the engine that makes the
report reads the four statuses. A new marker or front-matter field was rejected, since the
registry already prescribes the sentence and existing indexes already carry it.

### D2. A reused number is not reported

Only history shows that a number once held another decision, and no reading of it was found that
is right. Read on 2026-12-23 over the accepted branches of 20 governed repositories:

- A changed file name is no sign. In di-effect alone 41 numbers changed their file name, by the
  move from `adr-` to `dr-`, and the form allows a change of the topic in a name.
- A changed `date` is no sign either. The one real case, DDWG's DR-0004, had no `date` in the
  front matter of its earlier record, so this reading misses the case that prompted it.

That case is repaired in DDWG (its DR-0011). A report that is wrong far more often than right was
rejected; the finding returns when a second real case shows a reading that separates them.

### D3. Each record's end is read from history

The banner's date is the day of the first commit that marks the record as ended, or of its removal
where none does. The records' own change tables were rejected as the source: DR-0007's names
2026-07-28, and the tree had marked it superseded on 2026-07-20.

| Record  | Status     | Ended      | Successor or reason                                          |
| ------- | ---------- | ---------- | ------------------------------------------------------------ |
| DR-0001 | deprecated | 2026-08-15 | the generated artifact topology reference carries the ruling |
| DR-0002 | superseded | 2026-07-08 | DR-0004                                                      |
| DR-0003 | deprecated | 2026-08-15 | the source of the prove command carries the ruling           |
| DR-0004 | deprecated | 2026-07-29 | the Docs Registry replaced it; it names no successor record  |
| DR-0005 | deprecated | 2026-08-15 | the governance compiler page carries the ruling              |
| DR-0007 | superseded | 2026-07-20 | DR-0004                                                      |
| DR-0008 | deprecated | 2026-07-25 | the quality specification replaced it                        |

DR-0003 and DR-0005 were still accepted when they were removed, and no later record ended them.
They return as deprecated, which the form defines as a record whose reason now lives with the
current owner. Returning them as accepted was rejected: it would put two rulings back in force
that no one has reviewed since August. `superseded_by` names a record, so DR-0001, whose text names
the Change `model-promotion`, is deprecated as well.

`date` is the day that the record itself gives. The index showed the day of the first commit for
DR-0002 and DR-0007; their rows take the records' own days, 2026-07-07 and 2026-07-12.

### D4. The body changes only as the form allows

Status and date lines leave. A link to a file that left the tree becomes its commit and path, and
a link between two of the seven follows the new file name. Six of the seven hold commands, which
the docs registry admits in no record, ended or not; they lose their code format or are named in
words, as DDWG did for its DR-0011. Exempting ended records from that check was rejected: it would
change a blocking rule to keep a format. The banner stands under the title and under each
section heading, as the form says.

## Risks / Trade-offs

- [The lane `budget-recheck-0-2-0` also edits the index, and removing seven long rows realigns the
  whole table] → The lane that lands second applies its rows again and runs the formatter.
- [A repository gains a reported gap on its next ETHOS release] → The gap blocks nothing, and its
  repair names the record.
