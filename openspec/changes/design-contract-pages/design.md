# Design

## Context

The [proposal](proposal.md) names the problem: one contract page at the document ceiling, read in
three slices. The context reader (`src/ethos/repository/context.py`) already defines the reader
tasks. It names six sections of the contract for `product-meaning`, three for `adoption` (Binding
Taxonomy, Configuration Boundaries, First-Hour UX) and two for `recovery` (Runtime And State
Authority, Bounded Maintainer Recovery). The adoption sections sit under two unrelated parents, Git-
Native Repository Substrate and Isomorphic Adopter Governance, and the recovery sections under the
second.

Other owners bind the page by path and anchor. The paradigm's design owner names the path and seven
required anchors, all outside the moved sections. The paradigm's required documents name the path.
The wheel's force-include map and the sdist's include list ship it, because the context reader
reads the packaged copy. Fifty-four links from 25 files reach 18 of its anchors; eight of them, in
five files, reach a moved section.

The Docs Registry fixes how a split is done: by reader question and responsibility, with every
still-live obligation mapped to its owner, navigation and consumers repaired, and retrieval tested
before and after. It also fixes when a page is normative: when it is the Product Design Contract or
a higher owner links it as the owner of a named subject.

## Goals / Non-Goals

Goals:

- Each reader task that the context reader serves for adoption and recovery reads one page of its
  own, with no other section in it.
- No sentence changes: every block of the old page is in exactly one new page, word for word.
- Every consumer of the old path and the moved anchors follows: the context reader, packaging, the
  paradigm's required documents and the eight links.
- All three pages wrap at 100 columns.

Non-goals:

- Reading pages by a declared role, or generated navigation (step C4 of the documentation plan).
- Regrouping sections into different reader tasks than the context reader serves today.
- Any edit to the docs outside the contract beyond the links and lists that name it.

## Decisions

### 1. The umbrella keeps the contract's path

`docs/governance/product-design-contract.md` keeps every section that no adoption or recovery
reader reads, and names the two new pages in its opening. Its path, its seven required anchors and
46 of the 54 inbound links stay as they are, and so do the design owner, the projections and the
axioms' derivation link.

Rejected: three new paths with the old one as a stub. A stub is a second carrier for nothing: the
umbrella already holds most of the text, and the registry forbids a page that only restates.

### 2. Two pages, by the reader tasks the product already serves

`docs/governance/adoption-contract.md` holds the three adoption sections, in their old order;
`docs/governance/recovery-contract.md` holds the two recovery sections. Each was a `###` subsection
and becomes a `##` section of its page; its text, and so its anchor, is unchanged. Each page is
`role: policy` and `state: canonical` with a `canonical_for` subject, says that it is part of the
Product Design Contract and links the umbrella.

The umbrella names each page as the owner of its subject, which is what makes the page normative
under the Docs Registry; the governance index lists both.

Rejected: keeping Binding Taxonomy on the umbrella. Its text names what a profile binds (mandatory
and optional bindings), and the adoption reader reads it today; moving it elsewhere would regroup a
reader task, which is not this Change's decision.

### 3. The readers keep their form

The context reader keeps each source as a path, a role and section names; only the path of the
`adoption` and `recovery` sources changes. Its result keeps every role and section name, so an
agent following `agent_guidance.sources` reads the same text at a new path. Reading a whole page by
a role declared in the page is C4's change.

The wheel's force-include map and the sdist's include list each gain the two pages. The paradigm's
required documents gain them after the umbrella, so the repository audit refuses a tree that loses
one.

### 4. The text moves verbatim and is rewrapped by the formatter

The sections are cut by heading, and Prettier, the repository's Markdown formatter, rewraps the
three pages once with `--prose-wrap always --print-width 100`; the repository's own setting stays
`preserve`, so later edits keep the new wrap. A block comparison of the old page with the new pages,
whitespace normalized and heading level ignored, shows every old block exactly once and only the
new pages' front matter, titles, purpose and see-also lines and the umbrella's paragraph naming the
pages added.

Each page's purpose line names every subject its sections carry and says that each section keeps
the scope it had in the contract: Binding Taxonomy and Configuration Boundaries under Git-Native
Repository Substrate, First-Hour UX and both recovery sections under Isomorphic Adopter Governance.
A section that moves to a page named for one reader task does not narrow to that task.

A tool survey on 2026-12-11 found nothing that cuts a Markdown page by heading; the cut is a one-time
move with no product code. Prettier covers the rewrap.

### 5. Obligation map

| Section                                                                                                                  | Owner after this Change |
| ------------------------------------------------------------------------------------------------------------------------ | ----------------------- |
| Product; Root Constraint; Construction And Evolution Discipline                                                          | umbrella                |
| Semantic Kernel and its four subsections                                                                                 | umbrella                |
| Invalid-State Taxonomy                                                                                                   | umbrella                |
| Git-Native Repository Substrate; Lane, Review, And Integration Roles; Local Object Authority And Remote Projection       | umbrella                |
| Binding Taxonomy; Configuration Boundaries                                                                               | adoption page           |
| Isomorphic Adopter Governance; Documentation, Evidence, And Operational Resources; Evidence Planes And Completion Claims | umbrella                |
| First-Hour UX                                                                                                            | adoption page           |
| Runtime And State Authority; Bounded Maintainer Recovery                                                                 | recovery page           |
| Feedback Intent Preservation; Bounded Change Granularity; Projection Homomorphism; Invariants                            | umbrella                |

The Invariants list stays whole on the umbrella; invariant 11 states the recovery page's
transaction in one line, as it did before.

## Risks / Trade-offs

- A link outside this repository to a moved anchor now lands on the umbrella without its section.
  Only links inside the repository are counted and repaired; external ones are not known.
- An agent holding a path from an earlier `ethos status` reads the umbrella for adoption or
  recovery until it reads status again; the section names it holds still exist, on the new page.
- The rewrap changes almost every line of the umbrella, so `git blame` on it starts here; the block
  comparison is the evidence that no sentence changed.

## Migration Plan

One landing. A runtime built before it reads the old page from its own package, so nothing reads
across versions.

## Review Record

One independent review of the whole Change, by a reviewer that had not seen it, on 2026-12-11. It
reported one important and six minor findings; each is answered in the Change.

1. Important: the recovery page carries the materiality rule and the dependency supply and
   latest-stable policy, but its purpose, its `canonical_for` and the umbrella's naming paragraph
   name neither, and the purpose narrows them to the runtime. Answer: all three now name dependency
   supply and materiality, and the purpose says both sections keep the scope they had under
   Isomorphic Adopter Governance (Decision 4). The umbrella's mention of material mutation finds its
   owner in the naming paragraph.
2. Minor: the adoption page's purpose narrows binding and proof selection and the public surface and
   launch rules to adoption. Answer: its purpose and `canonical_for` name proof selection and the
   public product surface, and the purpose says each section keeps the scope it had in the contract.
3. Minor: the proposal says the move needs no product constant changed by hand, yet the context
   reader's paths and the packaging lists are edited by hand. Answer: the proposal now says only the
   paradigm's required documents change in one declared place, and the rest by hand.
4. Minor: Decision 4 leaves the umbrella's naming paragraph out of the blocks the comparison adds.
   Answer: Decision 4 names it.
5. Minor: the writing-standard test reads only the umbrella, so a second citation on a new page
   would pass. Answer: the test reads the umbrella and every page that the umbrella names as an
   owner and that says it is part of the contract, and requires one citation across them; a page
   the umbrella names for another subject, such as the Docs Registry, is not one of them.
6. Minor: the context test passes on any link to a page, a see-also link included. Answer: it
   requires the naming form, the page's link followed by "owns", in the umbrella's text.
7. Minor: no changelog entry, though `ethos status` reports new source paths and the packages ship
   two more files. Answer: `CHANGELOG.md` records the split under Unreleased.
