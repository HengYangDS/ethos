# Tasks: upload the hosted verification report only when the job wrote one

## 1. Gate the common model's GitHub upload step

- [ ] 1.1 `.config/ci/verification.cue` gives the GitHub verification job's upload step
      `if: "${{ !cancelled() && hashFiles('\(policy.report_path)') != '' }}"` and keeps
      `"if-no-files-found": "error"`; `tests/unit/projection/test_verification_model.py` compiles a
      non-default `report_path` and asserts the condition, the error setting, the retention and the
      paths, and passes.
- [ ] 1.2 `openspec/changes/hosted-upload-with-report/specs/quality/spec.md` states the added
      requirement; `openspec validate hosted-upload-with-report --strict` passes.

## 2. Verify the whole change

- [ ] 2.1 The focused projection tests and ruff check and format pass on the touched files.
- [ ] 2.2 The architecture tests pass on the lane's content.

## 3. Review

- [ ] 3.1 The lane's independent review and its triage answer every finding.

## Workflow follow-up

- Archive the Change and prove the archived head; land and publish the ETHOS distribution, then
  tell the architecture-publisher session the released version and commit.
