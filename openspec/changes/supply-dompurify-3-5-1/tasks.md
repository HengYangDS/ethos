# Tasks

## 1. Lock move and records

- [x] 1.1 Pin `dompurify` at 3.5.1 in `package.json`'s `overrides` and refresh `package-lock.json`
      through the native npm resolver. Done when the lock holds 3.5.1 with its integrity, the
      lock diff touches only the `dompurify` entries, and `package.json` and the lock agree.
- [x] 1.2 Rebind the two production-release dispositions in
      `.config/checks/dependency-vulnerabilities/policy.toml` to the moved lock's `lock_sha256`
      and add this move to their rationale's rebinding history. Done when each `lock_sha256`
      equals the current lock's sha256.
- [x] 1.3 Record the fix under the 0.2.0-beta.13 security section of `CHANGELOG.md`. Done when
      the changelog form and Prettier accept it.

## 2. Lane only

- [x] 2.1 Run the production-release dependency audit at the lane head. Done when the decision is
      pass with `unapproved []` and the two accepted findings still reported.
- [ ] 2.2 Pass the pre-check and readiness at the committed head. Done when each passes.
- [ ] 2.3 Queue the full proof at the committed head under one host ticket and record its result.
      Done when the proof passes.

## Workflow follow-up

- The release head moves: after the landing, both forges' main and dev name the new head, the
  release-head qualifications run again there, the copies run closes there, the release audit
  passes there, and the release-day chain is re-armed for the new head before 00:05 on 2026-12-05.
