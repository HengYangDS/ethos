# Design

## Context

See [proposal.md](proposal.md). Two lock entries hold tar. `node_modules/tar` 7.5.24 is the one
that `skills` 1.8.1 resolves. `node_modules/npm/node_modules/tar` 7.5.22 belongs to the bundle of
npm 12.2.3, and an override cannot reach inside a bundle. `skills` 1.9.1, its latest release, still
declares `tar ^7.5.22`, and OpenSpec 2.2.0, its latest release, pins `skills` 1.8.1.

tar 8.0.0 to 8.0.4 were published from 2026-11-28 to 2026-11-30 (UTC). tar 8.0.4 declares no
dependency and requires Node 22 or later; the product locks Node 26.13.1. `skills` calls tar in one
function, which extracts a skill archive with `tar.x` and the options `strict`, `filter`, `cwd`,
`preservePaths`, `noChmod` and `file`; its filter reads `tar.ReadEntry` and an entry's `type` and
`size`. OpenSpec imports `skills` in five modules, its configuration module among them. From its
CLI, `openspec config list` loads `skills` and with it tar; the other commands that the product's
adapter names, `list`, `status`, `validate`, `show`, `templates`, `instructions` and `archive`, load
neither.

`package.json` already overrides versions that advisories name: cross-spawn, glob and minimatch for
the whole tree.

The audit policy holds two acceptances, of the glob 13.0.6 and the minimatch 10.2.5 that npm 12.2.3
bundles. Each binds the sha256 of the lock that it was written for. The owner accepted both through
2026-12-16 and, on 2026-11-29, chose to carry them to a moved lock rather than remove them. Three
findings in npm's bundle have no record: GHSA-qxr8-q827-836c for that glob, GHSA-c859-jr93-m5j4,
published on 2026-12-01 (UTC) for that minimatch, and this advisory for the bundled tar. The audit
reports a finding without a record, and does not block on it, while npm 12.2.3 is observed as its
registry's latest release.

The supply image copies `package.json` and `package-lock.json`, so the image that the lane binds
does not match the moved lock.

## Goals / Non-Goals

**Goals:**

- Outside npm's bundle, the product lock holds no tar release that the advisory affects.
- The dependency gate passes on the moved lock, with no record that the owner has not given.

**Non-Goals:**

- Moving OpenSpec, `skills` or npm. OpenSpec 2.2.0 and npm 12.2.3 are their latest releases, and
  OpenSpec pins `skills` 1.8.1.
- An acceptance of this advisory or of GHSA-c859-jr93-m5j4. An acceptance is the owner's decision,
  and this Change writes no new one.
- Changing the dependency gate or its rules.
- A release. 0.2.0-beta.13 carries the override.

## Decisions

- **tar 8.0.4, the latest release.** 8.0.0 is the first release that fixes the advisory, and four
  releases followed it within three days. 8.0.4 is the newest and, when the lock was re-resolved,
  was older than the repository's release age of 24 hours.
- **The override covers the whole tree,** like those of cross-spawn, glob and minimatch. `skills`
  is the only package outside npm's bundle that resolves tar.
- **The override has an exit condition.** When the lock holds an OpenSpec release whose `skills`
  accepts a fixed tar, the supply move that adopts it removes the override.
- **The two acceptances follow the lock.** They accept an artifact, the npm 12.2.3 whose integrity
  they bind, and this move does not touch npm. Under the owner's choice of 2026-11-29 the records
  are carried, so `lock_sha256` changes and the artifact, the scope and the expiry do not. Each
  rationale names this rebinding and the three findings in the bundle that have no record.
- **No finding gets a new record.** The bundled tar 7.5.22 and, under GHSA-c859-jr93-m5j4, the
  bundled minimatch are reported while npm 12.2.3 is its registry's latest release; once it no
  longer is, the audit blocks on them as it does on GHSA-qxr8-q827-836c.
- **The known-defect entry keeps its file.** It is the same defect, grown by one bundled package,
  so its title and text gain the tar copy and the two advisories.
- **The supply image is rebuilt before the proof.** The image copies `package.json` and
  `package-lock.json`.

## Risks / Trade-offs

- [tar 8 is a major release, and `skills` declares tar 7] → `skills` reaches tar through one call.
  With that call's options, tar 8.0.4 and tar 7.5.24 extract the same fixture archive, compressed
  and plain, to the same files and refuse the same link entry. From an installation of the moved
  lock OpenSpec 2.2.0 starts, and `openspec config list`, which loads tar 8.0.4, succeeds. The
  OpenSpec tests run in the proof.
- [npm 12.2.3 stops being its registry's latest release before a release proof] → The audit blocks
  on the three findings in npm's bundle that have no record, whatever the newer npm bundles. `dev`
  has carried this risk since GHSA-qxr8-q827-836c. The remedy is a supply move to that npm, which
  ends the two records, or an acceptance by the owner.
- [The registry's latest npm cannot be observed during a proof] → The audit blocks that proof on
  the same findings, and the proof is run again.
- [Repositories run 0.2.0-beta.12] → Its lock holds no `node_modules/tar`, and its npm bundles tar
  7.5.22, as the npm of this lock does. The next release carries the override.
