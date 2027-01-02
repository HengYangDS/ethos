# Tasks

## 1. Release entry

- [x] 1.1 Move `VERSION` to `0.3.0-beta.4` and turn `[Unreleased]` into the `0.3.0-beta.4` entry, dated 2027-01-01; done at `0bb24fddc`: `VERSION` reads `0.3.0-beta.4`, the entry stands under an empty `[Unreleased]` heading, and `openspec validate beta-4-0-3-0-release --strict` passes.
- [x] 1.2 State every observable change the Changes archived since `v0.3.0-beta.3` and the source and document diff show, name the not-qualified journeys, and name the two deleted defects; done when the entry names the seventeen Changes' outcome, eight left out with a reason in `design.md`; done in `0bb24fddc` from the census of the sixteen Changes archived since `v0.3.0-beta.3`, and re-read at the refresh head `2f359e49a` on 2027-01-02 when `forge-template-defaults` had landed (named under Added, the entry dated 2027-01-02).
- [x] 1.3 Record what the release upgrades from: `ethos lane upgrade-from --json` at the lane head after the `VERSION` commit; done when `.ethos/release.toml` records the derived release under `[release.upgrade_from]` and the entry states the counts read; done at `9f8d8fafc`: `ethos lane upgrade-from --json` returned pass ready after recording `0.3.0-beta.3` = `attested-main`, with 22 subjects pinning 0.3.0-beta.3, 4 unread and no unrecorded installation.

## 2. Acceptance

- [x] 2.1 Read the lane's diff against `dev` with an independent review; done at review of `63c85bed7..0a595d7bd`: a fresh general-purpose agent covered every changed path; its findings (upgrade-from counts 23 subjects with 1 outside pinning 0.2.0-beta.12, the upgrade source wording, eight Changes left out, the CI range wording) are answered in the next commit.
- [x] 2.2 Pass the readiness check at the lane head with the lane's own interpreter; done at `5cb66e7d2`: `check.py` reported all pass (20 gates, interpretation `…/.venv/bin/python prove --host --execute at head 5cb66e7d2`) and `openspec validate beta-4-0-3-0-release --strict` passes.

Workflow follow-up, not tasks: one full proof of the archive head under one host ticket; landing;
closeout; publication to GitHub; the release tag; the lane's retirement.
