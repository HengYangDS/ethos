# Tasks

## 1. The issue-data kind

- [ ] 1.1 Declare `ROLE_ISSUE_DATA`, the two namespaces and the carrier's tree shape in
      `contracts/branch/roles.py`, and make `publication_ref_role` return `("issue_data",
      ROLE_ISSUE_DATA, False)` for `<namespace><64-hex>`. Done when the full-ref role test reads
      that triple for both namespaces and the unknown triple for `refs/bugs/x`, `refs/bugsy/x` and
      `refs/notes/commits`.
- [ ] 1.2 Show that no other caller of the resolver changes its verdict. Done when the existing
      tests of the publish request, the release-tag check, the commit-range baseline, rebuild
      readiness and the retirement pass unchanged in the lane's pre-check, and the full-ref role
      test shows a publish request for an issue ref refused before any remote write.

## 2. The push admission

- [ ] 2.1 Add `issue_data_admission` and call it first in `push_admission_report` and
      `ref_update_admission_report`. Done when tests through both entries admit a carrier-shaped
      creation and fast-forward to a declared peer with the keys the design lists, and refuse a
      deletion, a rewrite, an undeclared remote, a commit outside the shape, and `refs/bugsy/x`.
- [ ] 2.2 Scan issue data for protected peer identities. Done when a test under `peer_identity.mode
      = "required"` refuses an issue commit whose `ops` blob names a fed host, with the mode read at
      the accepted branch, and admits the same push once the peer advertises it.
- [ ] 2.3 Push real carrier data through the installed hook. Done when a test pushes `refs/bugs/*`
      and `refs/identities/*`, written in the carrier's shape, to a bare repository through the
      `pre-push` hook and both arrive, and a forced rewrite and a deletion are refused.
- [ ] 2.4 Write the changelog entry. Done when the documentation gates pass on it.

## 3. The gates before the proof

- [ ] 3.1 Run `ethos lane format --check` on the lane. Done when it reports no refusal and a second
      run reports the same.
- [ ] 3.2 Run the pre-check on the lane head. Done when it reports no finding.
- [ ] 3.3 Run the readiness tier on the lane head. Done when every gate it can run without the full
      proof passes.

## Workflow follow-up

- One independent review of the whole change before the archive.
- The cut of 2026-12-17 takes this Change only if the full proof shows no new gap and the
  publication tests keep every branch and tag verdict; otherwise it lands after 0.2.0.
- Next Changes, each its own: the `defects/` migration into the carrier after 0.2.0; the Forge
  push of issue data and any bridge, each asked of the owner first.
