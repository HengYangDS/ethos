"""GitLab's aggregate asserts the job set of every pipeline a merge is gated on."""

from typing import Any

SCHEDULE = {"if": '$CI_PIPELINE_SOURCE == "schedule"'}
MAIN = '$CI_COMMIT_BRANCH == "main"'
MAIN_DIFFERS = {"if": MAIN, "changes": {"paths": ["**/*"], "compare_to": "refs/heads/dev"}}
MAIN_NEVER = {"if": MAIN, "when": "never"}
ON_SUCCESS = {"when": "on_success"}
CONFORMANCE = [SCHEDULE, MAIN_DIFFERS, MAIN_NEVER, ON_SUCCESS]
AGGREGATE_RULE = {
    "if": '($CI_PIPELINE_SOURCE == "push" && $CI_COMMIT_BRANCH != "main")'
    ' || $CI_PIPELINE_SOURCE == "merge_request_event"'
}
NEEDED = ["ethos:commit-policy", "ethos:host-conformance", "ethos:npm"]
MERGE_GATED = (
    "push to a branch other than main",
    "merge request",
    "merge request with merged results",
)
MR = '$CI_PIPELINE_SOURCE == "merge_request_event"'
MR_MERGED_RESULTS = (
    MR + " && $CI_MERGE_REQUEST_SOURCE_BRANCH_SHA && $CI_MERGE_REQUEST_TARGET_BRANCH_SHA"
)
MR_DIFF_BASE = MR + " && $CI_MERGE_REQUEST_DIFF_BASE_SHA"
INFRASTRUCTURE_FAILURES = [
    "runner_system_failure",
    "stuck_pending_with_matching_runners",
    "stuck_pending_no_matching_runners",
    "no_updates_running",
    "no_updates_canceling",
    "api_failure",
    "scheduler_failure",
]


def _runs(rules: list[dict[str, Any]], event: str) -> bool:
    """Resolve one ordered rule list for one event, as GitLab does.

    The first matching rule decides, a rule without `if` is the catch-all, `when: never` keeps
    the job out, and a list that matches nothing keeps it out too. A clause this test does not
    know is an error.
    """
    for rule in rules:
        condition = rule.get("if")
        if condition is None:
            return rule.get("when", "on_success") != "never"
        if condition == '$CI_PIPELINE_SOURCE == "push"':
            runs = event == "push to a branch other than main"
        elif condition == MR_MERGED_RESULTS:
            # GitLab sets the source and target branch SHAs only in a merged-results pipeline.
            runs = event == "merge request with merged results"
        elif condition == MR_DIFF_BASE:
            # The default detached merge-request pipeline sets only the diff base SHA.
            runs = event == "merge request"
        elif condition == SCHEDULE["if"]:
            runs = event == "schedule"
        elif condition == MAIN:
            runs = event == "push to main"
        else:
            message = f"unknown rule condition: {condition}"
            raise AssertionError(message)
        if runs:
            return rule.get("when", "on_success") != "never"
    return False


def test_gitlab_aggregate_is_present_on_every_merge_gated_pipeline(gitlab) -> None:
    aggregate = gitlab["ethos:hosted-checks"]
    assert aggregate["rules"] == [AGGREGATE_RULE]
    assert aggregate["needs"] == [{"job": name, "artifacts": False} for name in NEEDED]
    assert aggregate["stage"] == "verify"
    assert aggregate["image"] == gitlab["ethos:verify"]["image"]
    assert aggregate["timeout"] == "5 minutes"
    script = " ".join(aggregate["script"])
    assert all(name in script for name in NEEDED)


def test_every_needed_job_resolves_to_running_where_the_aggregate_runs(gitlab) -> None:
    # The pinned lists keep the walk honest: a clause placed before the catch-all changes them,
    # and a job that would stop running fails here rather than at the forge.
    assert gitlab["ethos:host-conformance"]["rules"] == CONFORMANCE
    assert gitlab["ethos:npm"]["rules"] == CONFORMANCE
    for name in NEEDED:
        for event in MERGE_GATED:
            assert _runs(gitlab[name]["rules"], event), (name, event)


def test_a_rule_list_that_matches_nothing_keeps_the_job_out() -> None:
    # GitLab adds a job only when one of its rules matches, so a walk that reads "no clause
    # matched" as "runs" reports a job as present in a pipeline that excludes it.
    assert _runs([SCHEDULE], "schedule") is True
    assert _runs([SCHEDULE], "merge request") is False
    assert _runs([SCHEDULE], "push to a branch other than main") is False


def test_a_job_retries_only_on_infrastructure_failures(gitlab) -> None:
    """A job's own timeout or failure is a result; only the runner's and GitLab's failures retry."""
    assert gitlab["default"]["retry"] == {"max": 2, "when": INFRASTRUCTURE_FAILURES}
