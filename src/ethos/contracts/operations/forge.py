"""The `ethos forge` commands: a declared peer's coordinates, and one of its jobs by id."""

from ethos.contracts.operations.declaration import Command
from ethos.contracts.operations.declaration import CommandRequest
from ethos.contracts.operations.declaration import described
from ethos.contracts.operations.declaration import operation
from ethos.contracts.operations.declaration import switch


class TargetRequest(CommandRequest):
    """Name the peer whose coordinates are read."""

    peer: str = described(..., "The declared peer.")


class JobRequest(TargetRequest):
    """Name one job of the peer."""

    job: int = described(..., "The job's id on the peer.")


class RetryRequest(JobRequest):
    """Name the job to retry and the commit it has to belong to."""

    expect_head: str = described(..., "The commit that the job has to belong to.")
    apply: bool = switch("Post the retry instead of judging it.")
    authorize: bool = switch("Authorize the retry.")


FORGE_TARGET = Command(
    name="forge target",
    summary="Read a declared peer's provider, web URL, repository path and API coordinates.",
    request=TargetRequest,
    operations=(
        operation(
            "forge.target",
            "Resolve the peer's coordinates from the declaration and the local remote.",
            select="",
            request="peer",
            effects="read",
            exit_kind="verdict",
        ),
    ),
)
FORGE_JOB_SHOW = Command(
    name="forge job show",
    summary="Read one job of a declared GitLab peer by its id.",
    request=JobRequest,
    operations=(
        operation(
            "forge.job.show",
            "Read the job's status word, commit and pipeline.",
            select="",
            request="peer job",
            effects="read remote-read",
            exit_kind="verdict",
        ),
    ),
)
FORGE_JOB_RETRY = Command(
    name="forge job retry",
    summary="Judge or post the one retry of a failed or canceled GitLab job.",
    request=RetryRequest,
    operations=(
        operation(
            "forge.job.retry.probe",
            "Report whether the job may be retried, and write nothing.",
            select="apply=false",
            request="peer job expect_head",
            effects="read remote-read",
            exit_kind="verdict",
        ),
        operation(
            "forge.job.retry.apply",
            "Record the request, post the retry once and record its outcome.",
            select="apply=true",
            request="peer job expect_head authorize",
            effects="read remote-read local-evidence-write remote-write",
            authorization="authorize",
            exit_kind="verdict",
        ),
    ),
)

FORGE = (FORGE_TARGET, FORGE_JOB_SHOW, FORGE_JOB_RETRY)
