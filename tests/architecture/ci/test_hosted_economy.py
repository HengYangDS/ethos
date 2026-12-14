"""Hosted CI runs every host conformance leg and bounds each job's time, credentials and access."""

import json
import re

import yaml

LEGS = ["linux-x64 3.14", "macos-arm64 3.14"]


def test_every_event_runs_each_conformance_leg(github) -> None:
    selection = github["jobs"]["host-conformance"]["strategy"]["matrix"]["include"]
    # One supported Python version leaves no fuller tier: a push, a pull request, a batch head, a
    # rehearsed head and the drift schedule all run these same legs.
    match = re.fullmatch(r"\$\{\{ fromJSON\('(\[.*\])'\) \}\}", selection)
    assert match is not None, selection
    assert ["{platform} {python}".format_map(leg) for leg in json.loads(match.group(1))] == LEGS
    assert github["on"]["schedule"] == [{"cron": "0 19 * * 6"}]
    inputs = github["on"]["workflow_dispatch"]["inputs"]
    assert {name: value["type"] for name, value in inputs.items()} == {
        "supply_image": "boolean",
        "release_tag": "string",
        "release_head": "string",
        "journey_tag": "string",
        "journey_previous": "string",
        "scan_tag": "string",
        "qualify_head": "string",
        "rehearse_head": "string",
    }


def test_every_hosted_job_bounds_its_time_credentials_and_permissions(github, gitlab) -> None:
    jobs = github["jobs"]
    assert all(job.get("timeout-minutes") for job in jobs.values())
    assert all(job.get("timeout") for name, job in gitlab.items() if name.startswith("ethos:"))
    workflow = yaml.safe_dump(github)
    assert workflow.count("uses: actions/checkout@") == workflow.count("persist-credentials: false")
    assert "persist-credentials: false" in workflow
    assert github["permissions"] == {"contents": "read"}
    widened = [name for name, job in jobs.items() if "write" in str(job.get("permissions"))]
    assert widened == ["supply-image", "release-publish"]
    # The write job runs under the `release` environment, whose required reviewer binds the owner's
    # approval and whose branch policy admits `main` alone (2026-12-14). Nothing else pins the key:
    # a model edit that dropped it would unbind the gate with every other test green. The approval
    # is asked for only after the build legs passed, since the condition holds a status function.
    publish = jobs["release-publish"]
    assert publish["environment"] == "release"
    assert "needs.release-platforms.result == 'success'" in publish["if"]
