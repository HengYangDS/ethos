# Tasks

## 1. The issue-data kind

- [ ] 1.1 Add `ROLE_ISSUE_DATA` and the two namespace prefixes to `contracts/branch/roles.py`, and
      make `publication_ref_role` return `("issue_data", ROLE_ISSUE_DATA, False)` for them. Done
      when a unit test reads that triple for `refs/bugs/<64-hex>` and `refs/identities/<64-hex>`,
      and the unknown triple for `refs/notes/commits` and `refs/bugsy/x`.
- [ ] 1.2 Show that no caller of the resolver's third value changes its verdict. Done when the
      existing tests of the publish request, the release-tag check, the commit-range baseline and
      rebuild readiness pass unchanged, and one test shows a publish request for an issue ref is
      refused before any remote write.

## 2. The push admission

- [ ] 2.1 Add `issue_data_admission` and call it first in `push_admission_report` and
      `ref_update_admission_report`. Done when tests through both entries admit a creation and a
      fast-forward of an issue ref to a declared peer with `ref_kind: issue_data` and no commit
      range, and refuse a deletion (`issue_data_deletion_refused`), a rewrite
      (`issue_data_rewrite_refused`) and an undeclared remote.
- [ ] 2.2 Push real git-bug data. Done when a test that writes an issue with the carrier's commit
      shape (unsigned, empty message, operation blobs only) pushes `refs/bugs/*` and
      `refs/identities/*` to a bare repository through the installed `pre-push` hook and both refs
      arrive, and a forced rewrite of one is refused by the hook.
- [ ] 2.3 Write the changelog entry. Done when the documentation gates pass on it.

## 3. The gates before the proof

- [ ] 3.1 Run `ethos lane format --check` on the lane. Done when it reports no refusal and a second
      run reports the same.
- [ ] 3.2 Run the pre-check on the lane head. Done when it reports no finding.
- [ ] 3.3 Run the readiness tier on the lane head. Done when every gate it can run without the full
      proof passes.

## Workflow follow-up

- One independent review of the whole change before the archive.
- The cut of 2026-12-17 takes this Change only if the full proof shows no new gap and the
  publication tests return the same verdict for every branch and tag case as on accepted dev;
  otherwise it lands after 0.2.0.
- Next Changes, each its own: the `defects/` migration into the carrier; the Forge push of issue
  data and any bridge, each asked of the owner first.
