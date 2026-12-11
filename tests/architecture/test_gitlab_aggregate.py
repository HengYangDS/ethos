"""GitLab's aggregate asserts the branch-push job set by presence, not by a readable result."""

from typing import Any

NEEDED = ["ethos:commit-policy", "ethos:host-conformance", "ethos:npm"]


def test_gitlab_aggregate_asserts_the_branch_push_job_set(
    gitlab: dict[str, Any],
) -> None:
    aggregate = gitlab["ethos:hosted-checks"]
    assert aggregate["needs"] == NEEDED
    assert all(isinstance(name, str) for name in aggregate["needs"])
    assert aggregate["rules"] == [
        {"if": '$CI_PIPELINE_SOURCE == "push" && $CI_COMMIT_BRANCH != "main"'}
    ]
    assert aggregate["stage"] == "verify"
    script = " ".join(aggregate["script"])
    assert all(name in script for name in NEEDED)
    # The mirror holds: each needed job runs on a non-main push by one of these two clauses. If a
    # rule edit removed either, pipeline creation would fail rather than a job silently vanish.
    for name in NEEDED:
        runs = any(
            rule.get("if") == '$CI_PIPELINE_SOURCE == "push"' or rule.get("when") == "on_success"
            for rule in gitlab[name]["rules"]
        )
        assert runs, name
