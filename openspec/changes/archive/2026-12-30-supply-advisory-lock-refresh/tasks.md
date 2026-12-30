# Tasks

## 1. Overrides and lock

- [x] 1.1 Move the three `overrides` in `package.json` to tar 8.2.3, glob 15.0.20 and
      minimatch 11.0.31, then regenerate `package-lock.json` with npm at the declared
      24-hour release age. Done when `npm install --package-lock-only` succeeds, the lock
      holds only those three moved artifacts and their dependents, and `git diff` shows no
      hand edit.
- [x] 1.2 Run the dependency audit at the new lock and confirm the gate passes with no
      blocking subject; pillow 13.0.0 stays reported unfixed upstream. Done when
      `nox -s vulnerabilities` exits 0 and the dependency audit decision verdict is pass.
- [x] 1.3 Run the lane precheck, ruff and architecture tests at the committed head. Done
      when the precheck passes with 0 findings and the arch tests pass.
- [x] 1.4 Rebuild the supply image from the moved lock on the proposal ref and bind its
      digest in `.config/ci/pipeline.cue`, re-rendered into `.gitlab-ci.yml`. Done when
      the image currency and dual-forge projection tests pass on the bound tree.
