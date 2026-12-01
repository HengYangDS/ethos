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
lock. The owner accepted both through 2026-12-16 and, at the move to OpenSpec 2.2.0, chose to carry
them to the moved lock rather than remove them. On 2026-12-01 a third advisory,
GHSA-qxr8-q827-836c, was published for glob from 13.0.5 through 14.0.5. No record covers it.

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
- An acceptance of the third advisory. An acceptance is the owner's decision, and this Change
  writes no new one.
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
- **The two acceptances follow the lock.** They accept an artifact, the npm 12.2.3 whose integrity
  they bind, and this move does not touch npm. The owner's acceptance carries one term, its
  expiry, and at the previous move of the lock the owner chose to carry the records rather than
  remove them; this move does the same, so `lock_sha256` changes and the identity, the scope and
  the expiry do not. The rationale had named the next supply move as an end and said that the
  record changes the verdict. It now names the ends that hold, a move of the locked npm, the
  advisory's withdrawal, the expiry and the owner's withdrawal, and says that the third advisory
  still blocks where the two records apply. The third advisory gets no record. While npm 12.2.3
  is its registry's latest release the audit reports that finding and passes; once it no longer
  is, the audit blocks on it.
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
- [npm 12.2.3 stops being its registry's latest release before a release proof] → The audit blocks
  on the third finding in npm's bundle, whatever the newer npm bundles; the two acceptances cover
  the other two for the locked npm. `dev` has carried this risk since the third advisory. The
  remedy is a supply move to that npm, which ends the two records, or an acceptance by the owner.
- [The registry's latest npm cannot be observed during a proof] → The audit blocks that proof on
  the third finding, as it has on `dev` since the third advisory, and the proof is run again.
- [Repositories run 0.2.0-beta.12, which locks cross-spawn 7.0.6] → The affected code runs only on
  Windows. The next release carries the override.
