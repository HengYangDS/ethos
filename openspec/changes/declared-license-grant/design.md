# Design

## Context

The license check in `src/ethos/repository/paradigm/license.py` learns which license a repository
grants by matching the text of `LICENSE` against two SPDX templates that `licenses.toml` carries and
`paradigm.toml` pins by digest. A repository that grants anything else needs a `LicenseRef-`
identifier in a package manifest, which a repository without one cannot give. The proposal states
the problem; the facts below were read on 2026-12-08 at `dev` `e1abef9f0` and in the local governed
repositories.

Fifteen governed repositories are local, and each tracks `LICENSE`. Ten declare a license in a root
manifest; one of them carries the CC BY 4.0 legal code under `LicenseRef-CC-BY-4.0`. Five declare
none: ETHOS itself, aigw-cli, architecture-publications, data-department-work-guidelines and
di-effect, whose Apache-2.0 text keeps its only copyright line as the appendix placeholder. The
other team's three repositories were not read.

## Goals / Non-Goals

**Goals:**

- A repository grants any license and names it by its SPDX expression, with or without a package.
- One place declares the expression; every other place that states a license agrees with it.
- The paradigm carries no list of licenses and no text matcher.

**Non-Goals:**

- Checking that the text of `LICENSE` is the declared license.
- Several license files for a compound expression, or per-file licensing.
- Choosing a license for a repository, by a repair or otherwise.

## Decisions

**The declared expression is the license's identity.** PEP 639 makes `project.license` an SPDX
expression and npm's `license` field is one; neither ecosystem matches the license file's text
against it. The paradigm follows them: `packaging.licenses.canonicalize_license_expression`, already
a dependency of this module, validates any expression and accepts `LicenseRef-` identifiers, so no
list is needed. Surveyed alternatives: matching the text against the whole SPDX list (it ships the
list's templates and still cannot judge a holder for every license) and the REUSE specification
(it moves the grant to `LICENSES/<id>.txt` and asks for per-file information; a lone `REUSE.toml`
would claim a standard the repository then fails). REUSE is where a later extension to per-file
licensing would join; nothing is built for it now.

**One source per repository.** `pyproject.toml` gives the declaration when it declares a license,
then `package.json`. Only when neither does is `[release] license` in the release binding read. A
`[release] license` beside a manifest declaration restates it and is reported for deletion, as the
paradigm already reports restated values. `package-lock.json` is npm's derived copy: it must agree
and never declares. npm's `SEE LICENSE IN LICENSE` and `UNLICENSED` name no expression; the first
agrees with any declaration, the second declares nothing, as today.

**The release binding carries the declaration of a repository without a package.** The `[release]`
table registers every key with its reader (`RELEASE_KEYS` in `contracts/branch/roles.py`), so the
key `license` gets exactly one reader, this module. The paradigm already ties the grant to
distribution (a releasing repository must keep one). The profile binding was the other candidate; it
holds the governance profile and proof gates, not what a repository distributes. The key's name and
form follow PEP 639's `project.license`.

**No holder check.** A check that a copyright notice names its holder held only through the
templates: the Apache-2.0 text keeps its holder in NOTICE or file headers, and the CC BY 4.0 legal
code names none. No current governed repository relied on it; every MIT text in the fleet names a
holder. If naming the holder is wanted later, its standard carrier is REUSE's
`SPDX-FileCopyrightText`, as a requirement of its own.

**Who decided.** Three independent reviewers read the question on 2026-12-08 from the standards, the
contract and the adopter's side. Two chose the declaration alone; the adopter's reviewer chose to
keep the two templates as verifiers, to spare four repositories a new gap and to catch a text that
disagrees with its declaration. The product session chose the declaration alone, under the owner's
delegation of 2026-11-25 to decide design by best practice and to convene a committee when unsure:
keeping the templates leaves two sources of identity and a rule that differs by license, and the
migration it avoids is one line per repository.

## Risks / Trade-offs

- [A `LICENSE` that disagrees with its declaration passes] → accepted; a Forge's license
  detection, which reads the text, may then show another license. A repository that changes its
  license changes the text, the declaration and the README's wording together; the README's
  wording is not checked.
- [Four governed repositories report `license-grant` after the upgrade] → each adds one line; the
  gap's repair text names both places. ETHOS's own declaration lands in this Change.
- [A compound expression with one `LICENSE` text] → the paradigm checks the expression only; a
  dual license needs both texts, which PEP 639 `license-files` would later name.
- [Operand order] → two places that state `MIT OR Apache-2.0` and `Apache-2.0 OR MIT` compare as
  different expressions; the repair names the declared form.

## Migration Plan

ETHOS declares `license = "MIT"` in its `pyproject.toml` in this Change. Each other governed
repository that tracks `LICENSE` without a manifest declaration adds `license` under `[release]`, or
in its manifest, when it takes the release that carries this; the session that owns it is told the
line. Rollback is the previous release, whose `[release]` reader reports the `license` key as one it
does not know and whose matcher judges the text again; a repository that rolls back removes the key.
