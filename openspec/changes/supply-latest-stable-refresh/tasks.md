# Tasks

## 1. Change and npm supply

- [x] 1.1 Open this Change with its proposal, design and `skip_specs: true`. Done when
      `openspec validate --strict supply-latest-stable-refresh` accepts it.
- [x] 1.2 Move the two overrides in `package.json` and re-resolve `package-lock.json` through the
      native npm resolver with the 24-hour floor in effect. Done when the lock diff is confined
      to the moved entries and their transitive additions, every new version is the newest
      release older than 24 hours, and each removal is explained. At `0f84847e6`: 30 entries
      moved, none added, `proxy-from-env` removed because `axios` 1.22.0 no longer depends on it.

## 2. Python lock and Mise tools

- [x] 2.1 Re-resolve `uv.lock` with `uv lock --upgrade` under the lock's own settings in this
      lane. Done when `uv lock --check` passes and every moved package is the newest release the
      24-hour cutoff admits. 15 of 116 packages moved, the seven direct floors in
      `pyproject.toml` equal their locked versions, and `uv lock --check` passes.
- [x] 2.2 Move `uv` and `vale` with `mise upgrade --bump`. Done when `.config/mise/config.toml`
      and `.config/mise/mise.lock` name the new versions and `mise install` reports them
      installed. `mise ls --current` reports `uv` 0.13.13 and `vale` 3.30.0 installed.

## 3. CI supply

- [x] 3.1 Move the hosted CI's Mise pin `2026.11.14` → `2026.12.4` in every file that names it,
      with the release's four platform digests in the bootstrap record. Done when no CI
      configuration still names `2026.11.14` and the validation that reads the pin accepts it.
      Only `CHANGELOG.md` history still names it; the `ci_templates` session passes.
- [x] 3.2 Move `astral-sh/setup-uv` to v10.4.2 and `jdx/mise-action` to v5.5.0, pinned by commit
      SHA. Done when every occurrence names the new SHA and its version comment agrees. All 16
      `setup-uv` and the one `mise-action` occurrence name the tag's commit, read from GitHub; the
      repository carries no version comment beside these pins.
- [x] 3.3 Rebuild the CI supply image at this head and bind its digest and source commit. Done when
      `.config/ci/pipeline.cue` names the published digest and the commit it was built from, and
      the GitLab projection re-renders to them. Dispatch run 47947224793 on
      `proposal/supply-refresh-20261208` built and published it at `594ddb01b`, after the floor
      move changed `uv.lock`; the binding names
      `sha256:4877d56a098bc0f7458b6bc21a503faa15bae30d031b97c8aaf50793ffe0b76e` from that commit.

## 4. Records and gates at the new supply

- [x] 4.1 Rebind the dependency dispositions' `lock_sha256` to the moved locks with a history
      line. Done when the dependency audit reports the same accepted findings and no new blocking
      finding. The `vulnerabilities` session's decision passes on the moved lock.
- [x] 4.2 Record the refresh in `CHANGELOG.md`. Done when Prettier and Vale accept the entry.
      `format_check` and Vale with `.config/checks/vale/vale.ini` accept it.

## Workflow follow-up

- The format, structure, OpenSpec and supply gates, the pre-check and readiness, and the full
  proof run on the archived head under one host ticket; the proof's Attestation is the
  acceptance, outside the snapshot it verifies.
- After this Change lands and the next release is cut, its release-day records seal at the new
  head; the tag job's own conditions are the acceptance.
