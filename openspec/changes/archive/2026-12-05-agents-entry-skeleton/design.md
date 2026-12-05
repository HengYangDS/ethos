# Design

## Context

See the [proposal](proposal.md). Five facts decide the shape:

- The paradigm already owns the root document set: `[root] entry_documents` admits `AGENTS.md` and
  `required_documents` requires it. The report checks presence only
  (`src/ethos/repository/paradigm/report.py:194-200`), and `documents.py` reads tracked document
  text for the rules it owns, so document shape has one existing owner.
- The one blueprint is a literal: `_AGENT_ENTRY`
  (`src/ethos/adapters/repo/starter/formation.py:47-53`), written at `formation.py:133`. It names
  `agent_guidance.path`, while the result reports the guidance inside `governance_context`
  (`src/ethos/repository/context.py:91`, field at `src/ethos/result.py:81`), and it omits the lane
  prewrite rule. Nothing checked the copies, so both errors travelled into 6 repositories.
- The revealed precedent is `changelog-preamble-blueprint`: one declared sentence
  (`[release] changelog_preamble`), a whitespace-normalized containment check over one bounded
  region (`changelog.py:preamble_errors`), a gap named in `reporting`, and a formation blueprint.
- The product contract states the ownership the paragraph carries: "Official OpenSpec owns accepted
  intent" (`docs/governance/product-design-contract.md:528`) and one Change owns "bounded Change
  intent and progress" (`:547`).
- ETHOS's own entry already states the operating contract correctly, in its own words
  (`AGENTS.md`), which is the text the declared paragraph follows.

## Goals / Non-Goals

Goals:

- Every governed entry opens with the same operating contract, and the contract is current.
- One rule: the paragraph is written once, in the paradigm, and derived everywhere else.

Non-Goals:

- Binding the entry's heading or its local sections. They express each repository's own product and
  stay its own.
- Editing another governed repository here. This Change makes the gap visible; each repository
  adopts the paragraph in its own Change.

## Decisions

1. **Declare the paragraph in `[root] agents_entry`.**
   - **Rests on:** the root catalog already owns the entry documents; a second table would split
     one document's ownership between two places.
   - **Alternatives:** a new `[entry]` table; refused because it separates the paragraph from the
     document set it belongs to, and no other document has its own table.
2. **Judge the opening only: the text that follows a leading `# ` title and ends at the entry's
   first section heading, after whitespace normalization.**
   - **Rests on:** the mirrored changelog rule bounds its region the same way, and an entry contract
     read at the bottom of a 133-line file is not an entry contract.
   - **Alternatives:** containment anywhere in the file; refused because it admits a paragraph the
     reader reaches only after the local material. A level-two boundary alone; refused because it
     lets a level-three heading become the opening's end without any level-two section.
   - **Headingless entries:** with no heading to bound the opening, the first block is. A paragraph
     ends the opening; any other block starts it, so a list or a fence placed above the declared
     paragraph leaves no opening for it and the gap reports.
3. **Declare no heading rule.**
   - **Rests on:** 4 entry files use a descriptive first-level heading (`# Architecture Publisher`,
     `# symphron`, `# Controlled Web Ingestion Instructions`, `# Agent Entry Point`), and the heading
     carries a repository's own identity.
   - **Alternatives:** bind `# Agent Entry`; refused because the cost is a cosmetic rename in 4
     repositories and the value is nil to an agent that reads the file.
4. **Formation and the check read the entry document's name from the declaration.**
   - **Rests on:** the literal `AGENTS.md` had no owner, exactly as the paragraph had none; two
     copies of a name drift the same way. `[root] agent_entry_document` is validated to be one of
     the required documents, so a declaration that names a document nobody must track fails to load.
5. **The gap is a reporting obligation.**
   - **Rests on:** the intent is to make each repository's deviation visible for its own Change, as
     every obligation shipped after beta.10 does.

## Risks / Trade-offs

- Until each repository adopts the paragraph, its report names `agents-entry`. The gap does not
  block, and the repair is one paragraph prepended before the first local section.
- The paragraph quotes the result path `governance_context.agent_guidance.path`. If that key ever
  moves, the declaration is the one place the sentence changes; the check then reports every
  repository that still carries the old path, which is the desired behaviour.
- The opening split can include YAML front matter, which is not an entry contract. No governed
  entry carries front matter; if one does, the paragraph still has to appear between the title and
  the first section, which is the rule's intent.

## Migration Plan

None inside the product: the declaration is additive and the gap reports. Each governed repository
prepends the paragraph in its own Change, guided by its reported gap.
