## 1. Strengthen the rule walk

- [x] 1.1 In `tests/architecture/test_gitlab_aggregate.py`, make a rule list that matches nothing
      keep the job out, resolve the two merge-request clauses as separate events, and add a case that
      pins the no-match rule. Its completion condition: the file's tests pass, and a list holding
      only the `schedule` clause is asserted not to run for a merge request or a non-main push.

## 2. Correct the archived records

- [x] 2.1 In `openspec/changes/archive/2026-12-11-gitlab-aggregate-check/proposal.md`, replace the
      "single `true`" claim with the echo the job actually runs. Its completion condition: the
      sentence names the echo and agrees with `.gitlab-ci.yml`.
- [x] 2.2 In `openspec/changes/archive/2026-12-11-gitlab-aggregate-check/design.md`, qualify the
      claim that the branch-push pipeline is what gates a merge request. Its completion condition:
      no sentence in the file still asserts the premise its own correction calls wrong.
- [x] 2.3 In `openspec/changes/archive/2026-12-11-gitlab-aggregate-merge-requests/proposal.md`,
      state that the title stays as identity while the text and scenarios carry the extension. Its
      completion condition: the bullet no longer says the name changes.

## 3. Fast checks

- [x] 3.1 Run `ruff format --check` and `ruff check` with the repository policy and
      `--target-version py312`, the three test files under `.config/checks/pytest/pytest.toml`, and
      the repository's Markdown spacing rule over the four documents. Its completion condition: all
      pass and the working tree holds no other change.

## Workflow follow-up

- Prove the archived head under a host ticket and land it, as the two Changes before it did.
