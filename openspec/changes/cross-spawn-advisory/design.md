# Design

## Context

See [proposal.md](proposal.md). Three packages of the lock depend on cross-spawn and resolve to the
one entry `node_modules/cross-spawn`: `@fission-ai/openspec` 2.2.0 (`7.0.6`, exact), and ESLint and
foreground-child (both `^7.0.6`). OpenSpec loads it in three modules: `commands/config.js`,
`commands/workset.js` and `core/version-check.js`. cross-spawn 7.1.2 declares the same three
dependencies and the same Node range as 7.0.6. The code that differs is `lib/parse.js` and three
helpers under `lib/util`, and `parse.js` returns its input unchanged unless the platform is Windows.

`package.json` already overrides versions that advisories name: `glob` and `minimatch` for the
whole tree, and three packages under `markdownlint-cli2`.

The audit policy holds two acceptances, of the glob 13.0.6 and the minimatch 10.2.5 that npm 12.2.3
bundles. Each binds the sha256 of the lock that it was written for, so neither applies to a moved
lock, and each says that it ends at the next supply move after the move to OpenSpec 2.2.0. On
2026-12-01 a third advisory, GHSA-qxr8-q827-836c, was published for glob from 13.0.5 through
14.0.5. No record covers it.

The supply image also hashes the quality fixture's Python lock. The move that removed Windows
support declared macOS and Linux as the environments of the repository's own lock, but not of the
fixture's, which still resolves for every platform: it holds 15 Windows wheels and colorama, which
pytest needs only on Windows.

## Goals / Non-Goals

**Goals:**

- The product lock holds no cross-spawn version that the advisory affects.
- The dependency gate passes on the moved lock, with no record that the owner has not given.

**Non-Goals:**

- Moving OpenSpec, ESLint or any other package. OpenSpec 2.2.0 is its latest release and keeps the
  pin.
- A new acceptance for the copies that npm bundles. An acceptance is the owner's decision, and this
  Change writes none.
- Changing the dependency gate or its rules.
- A release. 0.2.0-beta.13 carries the override.

## Decisions

- **cross-spawn 7.1.2, the newest release of the 7 line.** 7.1.0 is the first release that fixes
  the advisory, and 7.1.1 and 7.1.2 follow it on the same line. cross-spawn 8.0.0 is outside the
  range that ESLint and foreground-child declare.
- **The override covers the whole tree,** like those of `glob` and `minimatch`. The three
  dependents share one lock entry, and the advisory names the version wherever it sits; an override
  under OpenSpec alone would leave the entry that the other two resolve free to stay at 7.0.6.
- **The override has an exit condition.** When an OpenSpec release depends on cross-spawn 7.1.0 or
  later, the supply move that adopts it removes the override.
- **The two acceptances are removed, not rebound.** Their own text ends them at this move, and a
  record for the moved lock would be a new acceptance. They would also no longer do what they were
  written for, to keep a newer npm release from stopping a release proof: with the third advisory
  unrecorded, the audit blocks on glob 13.0.6 once a newer npm exists, with or without them.
  Without a record the audit reports the three findings and passes while npm 12.2.3 is its
  registry's latest release.
- **The fixture declares the repository's environments, and a test holds them equal.** The fixture
  stands for a governed repository, and ETHOS supports macOS and Linux only. Relocked with uv
  0.13.10 from the existing lock, it keeps every version and loses only colorama and the wheels of
  other platforms. The test reads both declarations, so a later change of the repository's
  environments fails it until the fixture follows. It rides here because the image rebuild that the
  npm lock needs covers it too.
- **The supply image is rebuilt before the proof.** The image's manifest binds `package-lock.json`
  and the fixture's lock, so the image that `dev` binds does not match the moved locks.

## Risks / Trade-offs

- [cross-spawn 7.1.2 changes how OpenSpec, ESLint or foreground-child start a process] → On macOS
  and Linux `parse.js` hands the command on unchanged. The OpenSpec tests, the lint gates and the
  JavaScript tests run in the proof.
- [A newer npm release appears before a release proof] → The audit blocks on the three findings in
  npm's bundle unless that npm bundles fixed copies. `dev` has carried this risk since the third
  advisory. The remedy is a supply move to that npm, or an acceptance by the owner.
- [The registry's latest npm cannot be observed during a proof] → The audit blocks that proof, as
  it has on `dev` since the third advisory, and the proof is run again.
- [Repositories run 0.2.0-beta.12, which locks cross-spawn 7.0.6] → The affected code runs only on
  Windows. The next release carries the override.
