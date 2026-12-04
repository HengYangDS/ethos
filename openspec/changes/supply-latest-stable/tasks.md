# Tasks

## 1. Change and npm supply

- [x] 1.1 Open this Change with its proposal, design and `skip_specs: true`. Done when
      `openspec validate --strict supply-latest-stable` accepts it.
- [x] 1.2 Move the five direct pins and adjust the overrides in `package.json`, and move
      `package-lock.json` through the native npm resolver with the 1-day release age in effect.
      Done when the lock diff is confined to the moved entries and their transitive additions, and
      every new version is the newest release older than 24 hours.

## 2. Python lock and Mise tools

- [x] 2.1 Re-resolve `uv.lock` with `uv lock --upgrade` under the lock's own settings. Done when
      `uv lock --check` passes and every moved package is the newest release the 24-hour cutoff
      admits.
- [x] 2.2 Move `node`, `uv` and `cue` with `mise upgrade --bump`, keeping `python` at 3.14.10.
      Done when `.config/mise/config.toml` and `.config/mise/mise.lock` name the new versions and
      `mise install` reports them installed.

## 3. Records and gates at the new supply

- [x] 3.1 Rebind the dependency dispositions' `lock_sha256` to the moved lock with a history
      line. Done when the dependency audit reports the same accepted findings and no new
      blocking finding.
- [x] 3.2 Record the refresh in `CHANGELOG.md`. Done when Prettier and Vale accept the entry.
      The `[0.2.0-beta.13]` entry records the npm, Python and Mise moves, the held pins with their
      lift conditions, the cue 0.18 migration and the fixture's declared release age; the
      repository's format and prose gates pass at `67e87340b` (full proof Attestation
      `166babae502bb23c89f56f5d34a1933898a2478306ac3af113e8d9672763d9ef`).
- [x] 3.3 Run the repository's format, structure, OpenSpec and supply gates at the committed
      head. Done when each passes with the new supply. The full proof at `67e87340b` ran all 22
      planned gates and passed: among them `format-selection`, `source-format`, `ruff`,
      `markdown-lint`, `markdown-links`, `architecture-projection`, `module-layout`,
      `import-boundaries`, `source-budget`, `openspec`, `dependency-hygiene` and
      `repository-audit`.
- [x] 3.4 Pass the pre-check and readiness at the committed head. Done when each passes. The
      static pre-check (proof plan audit and OpenSpec lifecycle) passed at `67e87340b` on
      2026-12-05, and the readiness run passed at the same head.
- [x] 3.5 Queue the full proof at the committed head under one host ticket and record its result.
      Done when the proof passes. The full proof passed at `67e87340b` (Attestation
      `166babae502bb23c89f56f5d34a1933898a2478306ac3af113e8d9672763d9ef`, predicate
      proof:execution, payload
      `.git/ethos/payloads/prove/d9063ca90d7943caef7f2f19b7fbf587eed7955f50cff3862113a4d0b9dfca68.json`).

## 4. Workflow follow-up (after this Change lands)

- [x] 4.1 If the tag chain has not run, re-seal the 0.2.0-beta.13 release-day records at the new
      head: qualifications on both forges, copies-closed, and the release audit. Record the result
      in the release run directory. Done when the tag job's own conditions read true at the new
      head. The job read all six conditions true at `67e87340b` and tagged at 00:05:21: annotated
      tag `v0.2.0-beta.13` object `3377ab58f80f628e9aac19630cb4f27aed327040`, peeled
      `67e87340b41c9c1d1de0b9638b3efa3778ff6ce5`; published on GitLab and GitHub; the release chain
      exited 0 at 00:09:54; the release build run `47372851813` passed after a retry of the one
      job that a hosted-runner capacity failure cancelled. The record is
      `build/runtime/work/release-kit/runs/v0.2.0-beta.13/tag-result.txt`.
