# Tasks

## 1. The accepted specifications

- [x] 1.1 Search the specification deltas of every open Change at the lane's base for the 22
      requirement titles and the 32 scenario names of the design's tables. Done when the search
      names none, or each Change it names is re-homed first; the search is repeated before the
      landing. Read 2026-11-28 at ea1b46146, whose open Changes are those of HEAD: the delta
      specifications of every open Change, this one and the archive excluded, name none of the
      design's 25 requirement titles and 38 scenario names; repeated before the landing.
- [x] 1.2 Remove the 32 scenarios that the design lists from the accepted specifications, by
      deletions only. Done when a script that compares the accepted specifications at the lane's
      base and head names exactly the listed pairs of requirement title and scenario name, no added
      line and no changed statement, and `openspec validate --specs --strict` passes. Read
      2026-11-28: `retire-compare.py` over e7792f9d3..18f14d9e8 names 32 removed pairs, the 32
      listed, 0 added lines and 0 changed statements; `openspec validate --specs --strict` passes 12
      of 12.
- [x] 1.3 Put the retired, reworded and added accepted text to the owner with its Chinese meaning:
      the 32 retired scenarios and the 6 that leave with a removed requirement, by name and text;
      the reworded statements and scenarios; the two added requirements; the contract's two
      sentences; the decision record; and by name the two effects that no earlier release reported
      (a pipeline declaration naming `windows` stops compiling; a bind with a Mise pin that keeps
      the Windows rows, as task 5.4 measures it). The four pieces that stay are decided (the owner's
      decision of 2026-11-26). Done when his answer is recorded in the decision record; the lane
      does not land before. Read 2026-11-28: he approved all of it as shown; DR-0038 records his
      answer.
- [x] 1.4 Have the lane's independent review rerun the comparison of task 1.2 on the retiring commit
      and answer, for each of the 38 scenarios of the design's tables, whether the product still
      does it or which title states it. Done when the design's section "Review of the retirements"
      names the reviewer and the commit and resolves each answer that differs. Read 2026-11-28: an
      independent agent reader reran the comparison over e7792f9d3..18f14d9e8 (32 pairs, as listed)
      and agreed with 36 of the 38 answers; the two that differed are resolved in that section.

## 2. The product

- [x] 2.1 Remove every Windows branch of `src/ethos` and the code only it reached. Done when `rg -i
'windows|win32|os\.name' src/ethos` names only the script-kind detection
      (`repository/paradigm/scripts.py`, `orchestration.py`), the paradigm's `leaving_platforms`
      entry and the noun "windows" in the comment of `adapters/repo/attestation_lifetime.py`, the
      shipped hook declaration still holds both `posix` and `nt` and its reader accepts `nt` as the
      only key beside `posix`, the hook generation digest equals that of 0.2.0-beta.12, and the unit
      tests of the touched modules pass. Read 2026-11-28 at ba1b78f79: `rg` names only the
      paradigm's `leaving_platforms` and the comment of `attestation_lifetime.py`; the shipped
      declaration keeps `posix` and `nt`; the hook generation digest is 1a8c9526 in the lane and in
      the selected dev runtime, and since v0.2.0-beta.12 the declaration gained only comment lines
      outside the launcher; the touched modules' tests pass.
- [x] 2.2 Keep `git_object_trust_anchor_protection_failed` on a refused permission change and remove
      the three gap codes that lost their producer. Done when the trust-anchor tests pass and the
      gap registry's own tests pass. Read 2026-11-28: the trust-anchor tests (`test_filesystem.py`,
      `test_commit_trust.py`) and the gap registry's tests pass (160 passed with 2.3 and 3.2).
- [x] 2.3 Read a retention record that names the platform `windows` and report it. Done when the
      test of a record that names a leaving platform passes: the step stays retained and the audit
      names `repository_paradigm_retained_step_platform` among the gaps that do not block. Read
      2026-11-28: `tests/unit/repository/test_paradigm_orchestration.py` passes, including the
      record naming `windows`: the step stays retained and
      `repository_paradigm_retained_step_platform` is reported, not armed.

## 3. Delivery and CI

- [x] 3.1 Remove the Windows legs, the dispatch input and the optional and emulated release legs
      from `.config/ci/pipeline.cue`, and regenerate the GitHub workflow. Done when the projection
      check reports nothing but `supply_image_stale` (task 5.1 clears it) and the workflow names no
      Windows runner. Read 2026-11-28: the architecture tests fail only on `supply_image_stale` (two
      tests), and neither the workflow nor the CI model names Windows (`rg -i windows`, 0 lines).
- [x] 3.2 Give release assembly one list of hosts, and the shared test helper
      `tests/support/release_legs.py` the same one host set. Done when a leg whose runtime is not
      its declared host's is refused with `release_assets_distribution_mismatch` and a missing host
      with `release_assets_platform_missing`. Read 2026-11-28: the release assembly tests pass,
      including `release_assets_distribution_mismatch` for a leg with another host's runtime and
      `release_assets_platform_missing` for a missing host.
- [x] 3.3 Remove the Windows platform records from the Mise lock, declare the Python lock's two
      environments, and remove the constraint `uv<0.13.9` with its comment. Done when `uv lock
--check` and `mise install --locked` pass, neither lock names Windows, and `pyproject.toml`
      holds no `uv<` constraint. Read 2026-11-28: neither lock names Windows, `pyproject.toml` holds
      no `uv<`, the environments are declared, and `uv lock --check --offline` and `mise install
--locked` pass.

## 4. Tests and records

- [x] 4.1 Remove the Windows-only test cases and `tests/support/windows_host.py`, and the Windows
      leg of `tests/support/release_legs.py`; lower the decision-density baseline to the measured
      scores. Done when the whole pre-check passes. Read 2026-11-28: it passed at 420984cfc (9,345
      tests passed, 1 skipped, 0 findings); its coverage phase was cut at 59 % on purpose, so the
      90 % check of the added lines is left to the coverage floor of the full proof.
- [x] 4.2 Carry the reworded and the new requirement texts into the seven delta specifications. Done
      when `openspec validate windows-support-removal --strict` passes and the archive simulation
      validates every accepted specification. Read 2026-11-28 14:58 at ba1b78f79: `openspec validate
windows-support-removal --strict` passes and the archive simulation of every commit validates
      every accepted specification.
- [x] 4.3 Reword the contract's two sentences, the guides and the reference, and remove the two
      research passages that steer Windows work. Done when the Markdown gates pass and `rg -i
windows` over those files names only the decision record's link. Read 2026-11-28: `rg -i
windows` over the contract, `docs/guides` and `docs/reference` names nothing; the Markdown
      gates pass in each commit.
- [x] 4.4 Add the changelog entry and DR-0038. Done when DR-0038 records the owner's two decisions
      of 2026-11-26 and his answer of task 1.3, each by its date and without his verbatim words, and
      the changelog entry names the step an adopter takes as task 5.4 measured it. Read 2026-11-29:
      DR-0038's Evidence and Revisit names the decisions of 2026-11-26 and the answer of 2026-11-28;
      the changelog entry names the paradigm repair, or the rows removed with the lock's Windows
      entries, as task 5.4 measured them.
- [x] 4.5 Close the known-defect entry on a finished queue run (its `fixed_in` filled by the release
      Change), and reword and rename the entry on a slot bound to its holder to its remaining reach;
      the entry on removed steps that `openspec_spec_obligation_removed` does not see is on `dev`
      already. Done when the known-defect entries' own check passes and the lane's diff holds the
      two edits. Read 2026-11-28: the known-defect check passes (exit 0, every tag resolves); the
      lane closes the queue-run entry and renames the slot entry to its remaining reach.

## 5. Verification

- [x] 5.1 After the tests and documents are committed, publish the proposal and rebuild the supply
      image on the lane's GitHub proposal ref, then bind its digest and source commit in
      `.config/ci/pipeline.cue`. Done when the projection check reports no `supply_image_stale`.
      Read 2026-11-28: the supply build on the proposal ref at 7d4d8036c (GitHub run 46121969824)
      published the image digest 14278318b33a; both are bound, the projection check conforms, and
      the CI architecture tests pass (84, the supply image currency test among them).
- [x] 5.2 Run the whole pre-check and the readiness tier at the lane head, then the full proof; read
      the patch size and the source budget at that head into the design's "Measured". Done when the
      proof is proven at that head and "Measured" names that head. Read 2026-11-29 at `a2d65be88`:
      the readiness tier passed, the whole pre-check passed with no finding, and the full proof is
      proven with 34 gates and no gap; "Measured" names that head.
- [x] 5.3 Run the hosted qualification on GitHub and the full gate set on GitLab at the head. Done
      when every leg of the three platforms passes on GitHub, GitLab's pipeline passes, and neither
      holds a Windows job. Read 2026-11-29 at `a2d65be88`: the GitHub qualification run passed all
      11 jobs (the suite on macOS arm64 and Linux x64 for Python 3.12 to 3.14, the quality gates on
      Linux arm64); GitLab's two pipelines passed commit policy, host conformance, npm, verify and
      external links; no job of either names Windows.
- [x] 5.4 With the candidate archives of that run, bind copies of two governed repositories whose
      Mise pin lists the two Windows rows (`architecture-publications` and `ethos-film`): once with
      the rows left in place, once with them removed, and once upgraded by `ethos lane
repair-paradigm --pin`. Done when what `mise install --locked` and `mise lock` do in each case
      is recorded in the design's "Measured" and the changelog entry states the step an adopter
      takes. Read 2026-11-29 with the candidate of the full proof at `a2d65be88`: no governed
      repository lists the rows any more (their own commits of 2026-11-25 to 2026-11-28 removed
      them), so each copy is taken at the commit before its rows were removed; "Measured" records
      the results and what is not measured.
