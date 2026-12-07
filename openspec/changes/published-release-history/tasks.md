# Tasks

## 1. The reading

- [x] 1.1 Tie the refusal to its cause and to the other half of the closeout. Read 2026-12-05 under
      0.2.0-beta.12 in the adopter `dmgr`: a probe of a new proposal ref refuses six introduced
      commits (`commit_signature_missing`, `commit_subject_invalid`); 13 release-line commits reach
      the candidate through `748611f8a` and none reaches `origin/dev`; the defect is
      `proposal-ref-refused-for-merged-release-history`; the closeout half ships in
      `v0.2.0-beta.13` (`d3ada972d`).

## 2. The repair

- [x] 2.1 Exclude, for a new proposal ref, the commits the declared remote's release branch
      reaches, on every baseline path, a lane's accepted birth included. Done when a test admits a
      range whose only policy-breaking commits are published on that branch; a lane commit in the
      same range that breaks the policy is still refused; a commit that neither the accepted ref
      nor the release branch reaches is still refused; an absent or unreadable release branch
      leaves the range fully enforced; an existing proposal ref's range is unchanged; and the
      report names the excluded commit as `release_exclusion`, which a refused probe's read-only
      `git log` also leaves out.
- [x] 2.2 Close the defect entry `proposal-ref-refused-for-merged-release-history`: its state
      becomes closed, `fixed_in` names the release that carries this Change, and the changelog
      records the admission. Done when the repository's documentation gates pass on the head. If
      `fast-forward-prestate-identity` lands after this Change, its task 2.3 leaves the closed entry
      alone. Done: in this tree the entry reads `state = "closed"` with
      `fixed_in = "v0.2.0-beta.14"`, and the changelog's `0.2.0-beta.14` section records the
      admission.

## 3. The proof

- [x] 3.1 Prove the change: the repository's proof on the change's tree, with every gate that the
      profile declares. Done when it passes and its attestation is recorded. Done: the full proof
      passed on `9d946963f` with 34 gates on 2026-12-06 20:34, attestation `97df6859a6e6…`.

## Workflow follow-up

- The adopter's acceptance: `dmgr`'s Change `release-line-reconciliation` task 3.3 previews its
  publication under a release that carries this Change. Done when that preview passes on the
  adopter's candidate.
