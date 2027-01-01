# Tasks

## 1. Release entry

- [ ] 1.1 Move `VERSION` to `0.3.0-beta.4` and turn `[Unreleased]` into the `0.3.0-beta.4` entry, dated 2027-01-01; done when the changelog checks pass and an empty `[Unreleased]` heading stands above the entry.
- [ ] 1.2 State every observable change the Changes archived since `v0.3.0-beta.3` and the source and document diff show, name the not-qualified journeys, and name the two deleted defects; done when the entry names the sixteen Changes' outcome, seven left out with a reason in `design.md`.
- [ ] 1.3 Record what the release upgrades from: `ethos lane upgrade-from --json` at the lane head after the `VERSION` commit; done when `.ethos/release.toml` records the derived release under `[release.upgrade_from]` and the entry states the counts read.

## 2. Acceptance

- [ ] 2.1 Read the lane's diff against `dev` with an independent review; done when every finding is answered in a later commit or refused with a reason.
- [ ] 2.2 Pass the readiness check at the lane head with the lane's own interpreter; done when `check.py` reports all pass and `openspec validate beta-4-0-3-0-release --strict` passes.

Workflow follow-up, not tasks: one full proof of the archive head under one host ticket; landing;
closeout; publication to GitHub; the release tag; the lane's retirement.
