# Design

## Context

See the [proposal](proposal.md). Every version below was read on 2026-12-04 from the npm registry
(`registry.npmjs.org/<name>`), the lane's own `uv tree --outdated` and `mise outdated --bump`; the
24-hour release-age bound for npm is the repository's `npm_config_min_release_age = "1"` in
`.config/mise/config.toml`, for uv `exclude-newer = "24 hours"` in `pyproject.toml`, and for Mise
`minimum_release_age = "24h"`.

Readings:

| Group | Now | Newest admitted | Published (UTC) |
| --- | --- | --- | --- |
| npm direct | `@fission-ai/openspec` 2.2.0 | 2.3.0 | 2026-12-02T23:50 |
| npm direct | `eslint` 10.15.0 | 10.16.0 | 2026-11-27T16:23 |
| npm direct | `globals` 17.14.0 | 17.15.0 | 2026-12-01T13:53 |
| npm direct | `markdownlint-cli2` 0.24.1 | 0.24.2 | 2026-11-20T07:01 |
| npm direct | `prettier` 3.10.1 | 3.10.2 | 2026-12-03T08:35 |
| override | `glob` 14.0.6 | 15.0.0 | 2026-11-30T04:27 |
| override | `minimatch` 11.0.9 | 11.0.10 | 2026-11-30T19:39 |
| held | `cross-spawn` 7.1.2 | 8.0.0 | 2026-11-29T05:12 |
| held | `tar` 8.0.4 | 8.1.2 | 2026-12-03T20:35 |
| held | `python` 3.14.10 | 3.15.2 | outside support |
| Mise | `node` 26.13.1 | 26.14.0 | resolved by Mise under 24h |
| Mise | `uv` 0.13.10 | 0.13.12 | resolved by Mise under 24h |
| Mise | `cue` 0.17.1 | 0.18.0 | resolved by Mise under 24h |

Python: 19 unique packages behind the newest release the lock's `exclude-newer` admits, among them
`cryptography` 50.0.2 → 51.0.0, `uvicorn` 0.54.0 → 0.55.0 and `ruff` 0.17.5 → 0.17.6. The re-resolved
lock moves 31 packages in all: those 19 and 12 transitives that their dependents' moves admit.
`fastmcp` 4.2.6 no longer requires `authlib`, so `authlib` 1.9.9 leaves the lock.

## Goals / Non-Goals

Goals:

- Every movable pin sits at the newest release older than 24 hours, and every held pin carries
  its lift condition in the Change.
- The gates, the pre-check, the readiness check and the full proof pass at the new supply.

Non-Goals:

- A schedule that compares the pins to the newest release; that is `supply-currency-verb`'s scope.
- Any product code, spec or contract change.

## Decisions

1. **Move each group through its native resolver, not by hand.**
   - **Rests on:** npm, uv and Mise each carry the release-age setting; a hand-typed version is
     not age-checked and would bypass the bound.
   - **Considered:** editing `package-lock.json` and `uv.lock` by hand, which skips the
     resolvers' own consistency checks.
   - **Chosen because:** the resolvers write what the lock format declares, and each move stays
     reviewable as one diff.
2. **`cross-spawn` stays at 7.1.2.**
   - **Rests on:** 8.0.0's changelog (breaking changes: ES module with named exports only, no
     default export, `spawn.sync()` renamed `spawnSync()`), and its consumers' code: `eslint`
     does `const spawn = require("cross-spawn")` in `bin/eslint.js` and `lib/cli.js` and uses
     `cross-spawn.sync` in `lib/shared/runtime-info.js`; `foreground-child` requires `^7.0.6`;
     `@fission-ai/openspec` pins `7.0.6` exact. Node 26.13.1 supports `require()` of an ES
     module, but the namespace it returns is not callable, so the consumers break.
   - **Considered:** forcing 8.0.0 through the override and letting the gates find the break,
     which they would; patching consumers, which is not ours to do.
   - **Chosen because:** 7.1.2 already answers its advisories; the major buys no fix and breaks
     every consumer. Lift when `eslint`, `foreground-child` and `@fission-ai/openspec` call the
     named exports (`spawn`/`spawnSync`) or move off cross-spawn.
3. **`tar` stays at 8.0.4 for this Change.**
   - **Rests on:** 8.1.2 was published 2026-12-03T20:35Z; the 24-hour bound admits it from
     2026-12-04T20:35Z, after this Change's proof and after the 00:05 tag.
   - **Considered:** hand-typing 8.1.2, which bypasses the age check the repository chose.
   - **Chosen because:** the bound is the policy; the next supply window moves it. Lift: the
     next refresh after 2026-12-04T20:35Z.
4. **`glob` 15.0.0 goes in.**
   - **Rests on:** its changelog names one change for 15 (path-scurry 4, without minipass and
     lru-cache), its package keeps a CommonJS `require` entry beside the `import` entry, and
     `engines` (`20 || >=22`) admits Node 26.13.1. Its consumers (`eslint`, `test-exclude`, the
     Allure packages, `npm`) call the function or `glob.sync`, which 15 keeps.
   - **Considered:** staying at 14.0.6, which answers the same advisories; then the pin only
     tracks latest.
   - **Chosen because:** the owner asked for latest stable supply and the major carries no
     breaking change this tree hits; the gates confirm.
5. **`python` stays at 3.14.10.**
   - **Rests on:** the owner's 2026-11-26 decision that ETHOS supports Python 3.12–3.14, because
     its observer runs in its consumers' interpreters; 3.15.2 is outside the line.
   - **Chosen because:** a `--bump` on python would cross the declared support line. Lift: a
     support-line decision by the owner.
6. **`@fission-ai/openspec` 2.3.0.**
   - **Rests on:** its release notes (2026-12-02): commands and profiles unchanged; the new
     lifecycle actions and hooks stay inert without a `lifecycle:` block in
     `openspec/config.yaml`, which this repository does not declare; `validate --all` checks that
     block only when present. ETHOS's adapter reads the declared version from `package.json`
     (`src/ethos/adapters/openspec/cli.py`), so the identity checks follow the pin without an
     adapter edit.
   - **Chosen because:** it is the newest stable and the identity surface is version-driven.
7. **Rebind the dependency dispositions to the moved lock.**
   - **Rests on:** the owner's 2026-11-29 choice carried in the policy's own rationale; each
     earlier move (`openspec` 2.2.0, cross-spawn, tar, dompurify) rebound `lock_sha256` and added
     one history line.
   - **Chosen because:** the records' artifact, scope, approval and expiry do not change.
8. **Fix the cue 0.18 alias syntax instead of holding cue at 0.17.1.**
   - **Rests on:** the full proof read on 2026-12-04: cue 0.18.0's language version rejects the
     old-style label alias (`[Name=string]`) in `.config/ci/verification.cue` at five sites, and
     each alias is unused (its body never names it). Dropped, the model compiles under 0.18.0,
     the architecture module passes (30 tests), and the fail-injection fixture derives the version
     it injects from `.config/mise/config.toml` instead of a literal.
   - **Considered:** the Risk 2 fallback, holding cue at 0.17.1 with the reason recorded, which
     keeps the supply behind latest stable for a five-line syntax migration.
   - **Chosen because:** the migration changes no exported document, and the fallback would
     re-open the supply question the owner asked to close.
9. **The declared floors move with the lock; that is the repository's own rule, not a hand choice.**
   - **Rests on:** `tools/ci/dependency_hygiene.py` (`declaration_gaps()`) reports
     `direct_dependency_lock_mismatch` whenever a declared `name>=version` differs from the version
     `uv.lock` resolves, so the resolver's moves force each moved package's floor to its resolved
     version. Fifteen floors in `pyproject.toml` (runtime dependencies, the dev group and the
     build-system requirements) moved for that reason.
   - **Considered:** leaving the floors behind, which the dependency-hygiene gate refuses and which
     would ship a package whose declared range admits versions its own lock never tested.
   - **Chosen because:** one version per package is the policy's own statement; the floors bind
     consumers of the ETHOS package, whose observer runs in their interpreters, so they must state
     what the lock proves. `ty` crosses its major (0.0.105 → 1.0.0) as a development type checker
     that the shipped package does not include; `CHANGELOG.md` names it.
10. **The supply image's base uv is the locked uv.**
    - **Rests on:** the closeout review read `.config/ci/supply/Dockerfile:2` pinning
      `ghcr.io/astral-sh/uv:0.13.10-python3.14-trixie-slim` while `.config/mise/config.toml` pins
      uv 0.13.12; the image runs its own `uv sync` in the build and the offline smoke, and the
      GitHub legs run `setup-uv` 0.13.12 independently of the image, so both readers see one tool.
    - **Considered:** holding the base at 0.13.10 until a later refresh, which leaves the
      repository declaring two uv versions for one product.
    - **Chosen because:** the image is part of the supply this Change moves; the base now reads
      uv 0.13.12 with the tag's index digest `sha256:43543ac0…`, and the platform's `supply_image`
      workflow, which builds only on `dev` or `proposal/*`, rebuilds and rebinds the published
      image after this lands, as every earlier image move did.

## Risks / Trade-offs

- `eslint` 10.16.0 and `glob` 15.0.0 reach the gates through the npm seed; a gate failure names
  the consumer, and the plan is to hold that override back rather than patch consumers.
- `cue` 0.18.0 is a major and this repository's CI pipeline is declared in `.config/ci/pipeline.cue`;
  the pipeline gates run `cue` at its locked version and show a semantic change. Resolved by
  decision 8: the old-style aliases are gone and the install smoke proves the generated model
  compiles at the new language version. The fallback is no longer needed and is not exercised.
- The npm lock move changes `lock_sha256`; the audit's accepted records must be rebound in the
  same commit, or the dependency gate blocks on the bundled npm findings as unapproved.
- The release head moves, so the 0.2.0-beta.13 release-day records must be re-read at the new
  head before the tag; that work is the Workflow follow-up, not this Change.
