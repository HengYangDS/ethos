## ADDED Requirements

### Requirement: Source-budget recheck advisory

The native source-budget declaration SHALL own when the product budget must be reviewed again: a
recheck point for each bounded coordinate it names, and the product version at which the budget
was last reviewed. The source-budget report SHALL list each due recheck in its `advisory_gaps`
without changing its verdict, its required gaps, or its limits.

#### Scenario: An enforced coordinate reaches its recheck point

- **WHEN** the enforced value of a declared recheck coordinate is at or above its declared recheck
  point
- **THEN** the source-budget report lists `source_budget_recheck_due:<name>:<enforced>>=<point>`
  in `advisory_gaps`
- **AND** the report's verdict, `required_gaps` and limits are unchanged

#### Scenario: The tracked product version differs from the reviewed version

- **WHEN** the tracked product version differs from the `reviewed_version` the declaration names
- **THEN** the source-budget report lists
  `source_budget_recheck_due:version:<version>!=<reviewed>` in `advisory_gaps`
- **AND** a product version that cannot be read lists `source_budget_recheck_version_unreadable`
  in `advisory_gaps` instead of failing the report

#### Scenario: The recheck declaration is malformed

- **WHEN** a recheck point names no declared terminal coordinate, is not positive, or exceeds that
  coordinate's ceiling, or `reviewed_version` is not a canonical product version
- **THEN** the source-budget policy fails closed as `source_budget_policy_invalid:shape`
