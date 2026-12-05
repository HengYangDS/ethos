# Proposal

## Why

On 2026-12-02 the owner decided that a governed changelog names Keep a Changelog and Semantic
Versioning by name with unversioned links, in one sentence declared once by ETHOS, and that no
entry records a switch of format version (confirmed 20:1x). On 2026-12-04 he reported that the
requirement is still not met.

Measured 2026-12-04 over the 15 governed repositories:

- 9 of the 12 changelogs that carry a preamble name a format version in it: `architecture-publications`,
  `architecture-publisher`, `ddwg-essentials-film`, `ddwg-film`, `ethos`, `ethos-film`, `filmkit`,
  `rethinking-work`, `web-ingestion-benchmark`.
- The 3 without a version (`aigw-cli`, `data-department-work-guidelines`,
  `openai-responses-proxy`) still word the sentence differently from each other.
- 2 have no conventional sentence (`di-effect`, `dmgr`); `symphron` tracks no changelog.
- ETHOS declares no preamble, ships no blueprint, and checks nothing about it: the paradigm owns
  the file name and the heading grammar only, and `ethos adopt create` writes `# Changelog` with an
  empty `[Unreleased]`.
- Two accepted requirements still pin the format version:
  `openspec/specs/repository-paradigm/spec.md` and `openspec/specs/distribution/spec.md`.

The cause is structural: ETHOS owns the changelog's structure but not its words, so every
repository writes the same sentence again and they drift. Repairing the files without giving the
sentence one owner would let the same drift return.

## What Changes

- The paradigm declares the sentence once, as `[release] changelog_preamble`; a repository's
  preamble is compared against it instead of repeating its own version of the text.
- The paradigm report raises a `changelog-preamble` gap when a governed changelog's preamble does
  not carry that sentence, or links a versioned Keep a Changelog or Semantic Versioning page. The
  obligation reports before it refuses, as every obligation shipped after beta.10 does.
- `ethos adopt create` writes the blueprint — title, sentence, `[Unreleased]` — for a repository it
  forms.
- The two accepted requirements stop naming a format version and state the unversioned obligation.
- ETHOS's own changelog uses the sentence; the version it follows stays in the paradigm alone.

Released entries are not rewritten: the accepted requirement already keeps them as written, and two
repositories record a switch inside a released entry. An unreleased entry that records a switch is
removed by the repository's own change, not by this one.

Not breaking: no command, schema or result changes. One new reported gap joins an existing report.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: the version-identity requirement states the unversioned preamble and its
  check.
- `distribution`: the curated-release-notes requirement stops pinning a format version.

## Impact

- Product: `src/ethos/contracts/paradigm/paradigm.toml`, `src/ethos/contracts/paradigm/declaration.py`,
  `src/ethos/repository/release/changelog.py`, `src/ethos/repository/paradigm/report.py`,
  `src/ethos/adapters/repo/starter/formation.py`.
- Spec: one requirement in each of two capabilities.
- ETHOS's own `CHANGELOG.md` preamble.
- Fleet: each governed repository's own change replaces its preamble; this Change makes the gap
  visible to each of them.
