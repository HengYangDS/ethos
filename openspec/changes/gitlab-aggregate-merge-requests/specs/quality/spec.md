## MODIFIED Requirements

### Requirement: A branch-push pipeline holds the three jobs GitLab owes it

For a push to a branch other than `main`, and for a merge request, GitLab SHALL create a pipeline
only if it contains commit-range admission, host conformance and the npm package tests. The
assertion SHALL be the pipeline's own dependency graph, not a check that reads another job's result
after it ran. A pipeline for such an event that would omit one of the three SHALL NOT be created.
The aggregate that requires them SHALL fetch no artifact of the jobs it needs.

#### Scenario: A branch push carries all three jobs

- **WHEN** a branch other than `main` is pushed to GitLab
- **THEN** its pipeline holds commit-range admission, host conformance and the npm package tests
- **AND** the aggregate job that requires them reports success once they have run

#### Scenario: A merge request carries all three jobs

- **WHEN** GitLab creates a merge-request pipeline
- **THEN** that pipeline holds commit-range admission by the job's merge-request rule, host
  conformance and the npm package tests by their `on_success` rule
- **AND** the aggregate job is present in it, so an exclusion that applies only to merge requests
  cannot pass unseen

#### Scenario: A branch push would omit one of the three

- **WHEN** a rule change would leave a push to a branch other than `main` without commit-range
  admission, host conformance or the npm package tests
- **THEN** no pipeline is created for that push, and the forge reports the unsatisfied dependency
- **AND** the pipeline's absence, not a green pipeline, is what the change is seen as

#### Scenario: A main push is outside this requirement

- **WHEN** `main` is pushed to GitLab
- **THEN** this requirement says nothing about that pipeline's set
- **AND** the set that `main` runs is the one its own events declare
