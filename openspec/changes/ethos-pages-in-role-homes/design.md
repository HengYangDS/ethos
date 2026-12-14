# Design

## Context

The Change `role-home-table` declares the home of each role (DR-0044). A script over ETHOS's
pages at `ee1b6b647` compared each page's first-level directory with its role's home and found three
outside it. Their links, the directory indexes and the paradigm's `required` list name their paths.

## Goals / Non-Goals

**Goals:**

- Each of ETHOS's pages sits in its role's home, or is attached to the pages it serves.

**Non-Goals:**

- A change of any page's content or role. Each page's role fits it: the topology page defines
  where each generated output lives, which a reader looks up, and the other two explain the design.
- The check after 0.2.0, and any other repository's move.

## Decisions

**D1. Move the pages, keep their roles.** Each page's declared role describes it, so the page moves
to the role's home rather than taking a role that fits its directory. Rejected: changing the
topology page's role to `explanation`, which would describe its directory and not its content.

**D2. The learning page takes its subject's name.** `evolution-campaign.md` holds the subject
`ethos:learning-relations` under the title "Learning And Change Relations"; the old name described a
campaign that no longer exists. Moving it costs every link once, so the rename costs nothing more.
Rejected: keeping the old name, which a reader cannot find by its title.

**D3. Links in an accepted record are repaired.** DR-0006 links to the provenance page. The Docs
Registry admits a path repair with no change of meaning in an accepted record, so its links take
the new path without a mark.

## Risks / Trade-offs

- A link to an old path outside this repository breaks. None of the three pages is packaged
  (`pyproject.toml` lists the packaged pages), so an installed product carries no such link; an
  external reader follows the directory index.
