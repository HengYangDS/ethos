## 1. Short-circuit the code ceiling

- [x] 1.1 Add the regression that a tracked Python file below the ceiling is never measured while a file above it still is, and that an unparseable file of 20 lines is still a `code-size` gap.
- [x] 1.2 Decide from the physical line count in `code_size_gaps` before measuring, keeping the syntax check for Python sources at or below the ceiling.

## 2. Carry the paradigm report in status

- [x] 2.1 Add the regression that a governed fixture with one required paradigm gap reports it in `status` `required_gaps` and not a passing verdict, that a reporting-only gap changes neither verdict nor next action, and that an ungoverned directory carries no paradigm report.
- [x] 2.2 Compose the paradigm report into `inspect_status` for a valid profile, as its own outcome part with required gaps blocking and reported gaps carried apart.

## 3. Verify

- [x] 3.1 Run the two new regressions and the existing `tests/unit/repository/test_paradigm_report.py` and `tests/unit/domain/test_status_audit.py` suites.
- [x] 3.2 Measure `ethos status` and `repository_paradigm_report` cold on ETHOS's own tree and record both before and after.
