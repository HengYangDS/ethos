# Design

## Context

See [proposal.md](proposal.md). `semver` is a direct dependency of ETHOS, and no other locked
package depends on it. Two modules of the product import `semver.Version`:
`application/land/release_acceptance.py` orders the installed release against the committed
version, and `repository/release/changelog.py` parses a version carrier and the labels of the
changelog. Neither `src` nor `tools` calls `bump_build()`, so no path of the product reaches the
expression that the advisory names.

The advisory gives 3.1.3 as the first fixed release. `semver` 3.1.3 and 3.2.0 were both uploaded on
2026-11-26. In 3.2.0 the expression is a plain run of digits, and a version text may hold at most
`MAX_LENGTH`, 255, characters: `Version.parse` and the constructor raise `ValueError` above it.
`uv audit` reports no finding for a lock that holds 3.2.0.

The repository declares a release age of 24 hours for Python packages, and the dependency gate
requires each direct requirement to be one lower bound equal to the locked version. The supply
image copies `pyproject.toml` and `uv.lock`, so the image that `dev` binds does not match a moved
lock.

## Goals / Non-Goals

**Goals:**

- The Python lock holds no `semver` release that the advisory affects.
- The Python audit of the dependency gate reports no finding on the moved lock, and this Change
  writes no record.

**Non-Goals:**

- Moving any other package. The move of the whole supply to its latest stable releases is its own
  work.
- An acceptance of the advisory. A fixed release exists and the lock can take it.
- Changing the dependency gate or its rules.
- A release. 0.2.0-beta.13 carries the move.

## Decisions

- **`semver` 3.2.0, the release that the resolver selects.** `uv lock --upgrade-package semver`,
  under the declared release age, selects the newest release older than 24 hours, and that is
  3.2.0. Both 3.1.3 and 3.2.0 hold the fix; holding the lock at 3.1.3 would need a constraint line
  that a later move must remove.
- **The declared lower bound moves with the lock.** The dependency gate requires it, and
  `semver>=3.2.0` also keeps a later resolution from selecting a release that the advisory affects.
- **No acceptance is written.** The acceptances of the audit policy cover findings that the locked
  supply cannot leave. This finding ends with the move.
- **The supply image is rebuilt before the proof.** The image copies `pyproject.toml` and
  `uv.lock`, so the image that `dev` binds does not match the moved lock.

## Risks / Trade-offs

- [`semver` 3.2.0 refuses a version text that 3.1.2 parsed] → 3.2.0 limits a version text to 255
  characters and 3.1.2 has no limit; this Change found no other difference in parsing. The
  changelog reader turns a `ValueError` from `Version.parse` into its refusal of an invalid
  version, as it does for any malformed text. The release acceptance parses the product version of
  the installed build, which the build identity holds in canonical form. The tests of both readers
  and of the release identity run in the proof.
- [Repositories run 0.2.0-beta.12, which locks `semver` 3.1.2] → The installed product holds the
  affected function and calls it nowhere. The next release carries the move.
- [Another advisory blocks the gate before the proof] → GHSA-25mm-r35j-6hgm, published 19 minutes
  after this one, names the tar of the npm lock. The Change `tar-advisory` answers it in the same
  lane, and its move of the npm lock makes the image of this Change stale again.
