# Tasks

## 1. The recheck declaration and its reading

- [x] 1.1 Add `recheck = { python_product = 93000 }` and `reviewed_version = "0.2.0-beta.17"` to
      `[source_budget]` in `.config/checks/format-selection/policy.toml`.
- [x] 1.2 In `src/ethos/repository/policy/quality/source_budget.py`, let `Policy` read both
      declarations and fail closed on a recheck point that names no terminal coordinate, is not
      positive, or exceeds that coordinate's ceiling, on a `recheck` without `reviewed_version`,
      and on a `reviewed_version` that is not a canonical product version.
- [x] 1.3 In `src/ethos/domain/source_budget/measurement.py`, let `source_budget_report` list
      `source_budget_recheck_due:<name>:<enforced>>=<point>` for each reached recheck coordinate,
      `source_budget_recheck_due:version:<version>!=<reviewed>` for a differing tracked version, and
      `source_budget_recheck_version_unreadable` when the version cannot be read, in `advisory_gaps`
      only.

## 2. Records and tests

- [x] 2.1 Close DR-0047's open cleanup line with the `redundancy-cleanup` result and record that
      the source-budget report reads its revisit point.
- [x] 2.2 Add the source-budget tests: a reached recheck point and a differing version list their
      advisories without changing verdict or `required_gaps`; the unreadable version lists its
      advisory; each malformed recheck declaration fails closed as
      `source_budget_policy_invalid:shape`.
- [x] 2.3 Run the source-budget tests and the policy tests for the changed modules, and the
      source-budget gate on the lane tree. At `7cfd421bb`: 100 tests passed; the host-mode gate
      verdict is pass with `advisory_gaps` [].
