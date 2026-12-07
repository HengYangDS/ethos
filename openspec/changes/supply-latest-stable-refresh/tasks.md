# Tasks

## 1. Change and npm supply

- [x] 1.1 Open this Change with its proposal, design and `skip_specs: true`. Done when
      `openspec validate --strict supply-latest-stable-refresh` accepts it.
- [ ] 1.2 Move the two overrides in `package.json` and re-resolve `package-lock.json` through the
      native npm resolver with the 24-hour floor in effect. Done when the lock diff is confined
      to the moved entries and their transitive additions, every new version is the newest
      release older than 24 hours, and each removal is explained.

## 2. Python lock and Mise tools

- [ ] 2.1 Re-resolve `uv.lock` with `uv lock --upgrade` under the lock's own settings in this
      lane. Done when `uv lock --check` passes and every moved package is the newest release the
      24-hour cutoff admits.
- [ ] 2.2 Move `uv` and `vale` with `mise upgrade --bump`. Done when `.config/mise/config.toml`
      and `.config/mise/mise.lock` name the new versions and `mise install` reports them
      installed.

## 3. CI supply

- [ ] 3.1 Move the hosted CI's Mise pin `2026.11.14` → `2026.12.4` in every file that names it,
      with the release's four platform digests in the bootstrap record. Done when no CI
      configuration still names `2026.11.14` and the validation that reads the pin accepts it.
- [ ] 3.2 Move `astral-sh/setup-uv` to v10.4.2 and `jdx/mise-action` to v5.5.0, pinned by commit
      SHA. Done when every occurrence names the new SHA and its version comment agrees.

## 4. Records and gates at the new supply

- [ ] 4.1 Rebind the dependency dispositions' `lock_sha256` to the moved locks with a history
      line. Done when the dependency audit reports the same accepted findings and no new blocking
      finding.
- [ ] 4.2 Record the refresh in `CHANGELOG.md`. Done when Prettier and Vale accept the entry.
- [ ] 4.3 Run the repository's format, structure, OpenSpec and supply gates at the committed
      head. Done when each passes with the new supply.
- [ ] 4.4 Pass the pre-check and readiness at the committed head. Done when each passes.
- [ ] 4.5 Queue the full proof at the committed head under one host ticket and record its result.
      Done when the proof passes.

## Workflow follow-up

- After this Change lands and the next release is cut, its release-day records seal at the new
  head; the tag job's own conditions are the acceptance.
