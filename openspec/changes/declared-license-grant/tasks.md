# Tasks

## 1. The license is its declared expression

- [x] 1.1 Rewrite `license_gaps` in `src/ethos/repository/paradigm/license.py` to take the declared
      expression from `pyproject.toml`, then `package.json`, then `[release] license`; refuse an
      empty `LICENSE` and every place that states another expression; report a missing or invalid
      declaration and a `[release] license` beside a manifest declaration as `license-declaration`;
      remove the template matcher and the holder check. Done when the rewritten cases of
      `tests/unit/repository/test_paradigm_license.py` pass, one per scenario of the delta.
- [x] 1.2 Register `license` among the `[release]` keys in `src/ethos/contracts/branch/roles.py`,
      naming its reader in `src/ethos/repository/paradigm/release.py`. Done when a `[release]`
      table that declares `license` reports no unread key.
- [x] 1.3 Remove `src/ethos/contracts/paradigm/licenses.toml`, the `[license.templates]` digests in
      `paradigm.toml`, `license_template` and the templates field in `declaration.py`, and the gap
      code `paradigm_license_template_invalid`. Done when no source or test names them.
- [x] 1.4 List `license-declaration` under `reporting` in the paradigm contract,
      `src/ethos/contracts/paradigm/paradigm.toml`. Done when a tree without a declaration reports
      it among its reported gaps and not among its required gaps.
- [x] 1.5 Declare `license = "MIT"` in ETHOS's own `pyproject.toml`. Done when `uv lock --check`
      passes and the paradigm reports no license gap on the lane head.

## 2. Requirement texts and records

- [x] 2.1 Carry the texts into the spec delta of `repository-paradigm`. Done when strict validation
      accepts the Change.
- [ ] 2.2 Put the English texts and their Chinese meaning to the owner, with the four governed
      repositories that should add a declaration. Done when the owner has decided them, before the
      lane lands.
- [ ] 2.3 Add the changelog entry (`CHANGELOG.md`). Done when the documentation gates pass on the
      head.

## 3. Lane only

- [ ] 3.1 Pass the readiness tier at the lane head. Done when it passes on the committed head.
