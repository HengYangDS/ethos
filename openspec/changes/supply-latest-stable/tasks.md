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
- [ ] 3.2 Record the refresh in `CHANGELOG.md`. Done when Prettier and Vale accept the entry.
- [ ] 3.3 Run the repository's format, structure, OpenSpec and supply gates at the committed
      head. Done when each passes with the new supply.
- [ ] 3.4 Pass the pre-check and readiness at the committed head. Done when each passes.
- [ ] 3.5 Queue the full proof at the committed head under one host ticket and record its result.
      Done when the proof passes.

## 4. Workflow follow-up (after this Change lands)

- [ ] 4.1 If the tag chain has not run, re-seal the 0.2.0-beta.13 release-day records at the new
      head: qualifications on both forges, copies-closed, and the release audit. Record the result
      in the release run directory. Done when the tag job's own conditions read true at the new
      head.
