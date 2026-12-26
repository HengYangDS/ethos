"""Lane Lease transitions, and the handoffs that move a Lease to another holder.

Each operation takes the resolved root and its catalog request, runs the one owner of its effect
and projects that owner's report through `lease_result`, which summarizes the Lease the transition
left and, once it passes, points at the lane's status.
"""

import shlex
from pathlib import Path

from ethos.adapters.mutation.lane_lifecycle.handoff.transfer import export_cross_host_handoff
from ethos.adapters.mutation.lane_lifecycle.handoff.transfer import import_cross_host_handoff
from ethos.adapters.mutation.lane_lifecycle.handoff.transfer import revoke_cross_host_source
from ethos.adapters.mutation.lane_lifecycle.lease.acquisition import reacquire_lease
from ethos.adapters.mutation.lane_lifecycle.lease.operation import execute_lease_operation
from ethos.adapters.mutation.lane_lifecycle.lease.rebind import execute_lease_rebind
from ethos.adapters.mutation.lane_lifecycle.lease.revoke import execute_lease_revoke
from ethos.adapters.mutation.lane_lifecycle.lease.takeover import execute_lease_takeover
from ethos.adapters.repo.git import current_branch
from ethos.adapters.repo.git import repository_root
from ethos.adapters.repo.status.bindings import lease_generation
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.application.lane.result import lane_result
from ethos.contracts.coordination import CrossHostHandoffExportRequest
from ethos.contracts.coordination import CrossHostHandoffImportRequest
from ethos.contracts.coordination import CrossHostHandoffSourceRevocationRequest
from ethos.contracts.coordination import HolderRef
from ethos.contracts.coordination import LeaseOperationRequest
from ethos.contracts.coordination import LeaseTakeoverRequest
from ethos.contracts.operations.handoff import ExportRequest
from ethos.contracts.operations.handoff import ImportRequest
from ethos.contracts.operations.handoff import RevokeSourceRequest
from ethos.contracts.operations.handoff import TransferRequest
from ethos.contracts.operations.lease import ReacquireRequest
from ethos.contracts.operations.lease import RebindRequest
from ethos.contracts.operations.lease import RenewRequest
from ethos.contracts.operations.lease import ResumeRequest
from ethos.contracts.operations.lease import RevokeRequest
from ethos.contracts.operations.lease import TakeoverRequest
from ethos.contracts.outcome import os_error_gap
from ethos.contracts.semantic import Attestation
from ethos.contracts.semantic import parse_refusals
from ethos.normalization.coercion import integer
from ethos.normalization.coercion import object_sequence
from ethos.result import EthosResult

# The coordinates of a Lease generation, in the order its apply request names them.
_COORDINATES = ("generation", "expires_at", "branch", "holder_ref")


def lease_result(
    command: str, report: dict[str, object], *, next_action: str | None = None
) -> EthosResult:
    """Project one Lease transition: the Lease it left, its diagnostics and the next action.

    The next action is the given one, else the lane's status once the transition passes.
    """
    held = report.get("lease")
    lease = held if isinstance(held, dict) else {}
    summary = {
        "branch": report["branch"],
        "generation": integer(lease.get("generation")),
    }
    summary |= {name: str(lease.get(name) or "") for name in ("holder_ref", "expires_at")}
    passed = "ethos lane status --json" if report["verdict"] == "pass" else ""
    return lane_result(
        command,
        report | {"next_action": passed if next_action is None else next_action},
        summary=summary,
        diagnostics=_diagnostics(report),
        data=report,
    )


def _diagnostics(report: dict[str, object]) -> tuple[dict[str, object], ...]:
    """The report's diagnostics a result carries: each one that is a mapping."""
    items = object_sequence(report.get("diagnostics"))
    return tuple(item for item in items if isinstance(item, dict))


def current_lease_coordinates(root: Path) -> dict[str, object]:
    """Read the current Work Lane's exact Lease coordinates through native state."""
    repo = repository_root(root)
    branch = current_branch(repo)
    lease = lease_generation(leases_by_branch(repo).get(branch, {}))
    return {
        "branch": branch,
        **{name: lease[name] for name in _COORDINATES if name != "branch"},
    }


def _coordinates(
    root: Path, request: RenewRequest | ResumeRequest | RebindRequest
) -> dict[str, object]:
    """Return the request's coordinates; a preview reads those it omits from the current Lease."""
    given = request.model_dump(include=set(_COORDINATES))
    read = None in given.values() and not request.apply
    current = current_lease_coordinates(root) if read else given
    return {name: current[name] if value is None else value for name, value in given.items()}


def _current_lease(
    command: str, root: Path, request: RenewRequest | ResumeRequest | RebindRequest
) -> EthosResult:
    """Run one Lease operation on all four coordinates, refusing an apply that omits any.

    A preview without a Lease generation refuses as missing, and a passing preview names the
    exact request that applies it. A rebind runs through its own owner, which records the
    caller's binding only under the holder's authorization, so its apply names `--authorize`.
    """
    given = _coordinates(root, request)
    branch, unset = given["branch"] or "", None in given.values()
    if unset or not isinstance(given["generation"], int) or given["generation"] < 1:
        gap = "lease_coordinates_required" if unset else f"work_lane_lease_missing:{branch}"
        refusal = {
            "verdict": "block",
            "state": "blocked",
            "branch": branch,
            "lease": {},
        }
        return lease_result(command, refusal | {"required_gaps": [gap]})
    fields = request.model_dump(exclude={*_COORDINATES, "authorize"})
    operation = LeaseOperationRequest(operation=command.rpartition(" ")[2], **fields, **given)
    if isinstance(request, RebindRequest):
        report = execute_lease_rebind(root=root, request=operation, authorize=request.authorize)
        authorization = ["--authorize"]
    else:
        report = execute_lease_operation(root=root, request=operation)
        authorization = []
    if request.apply or report["verdict"] != "pass":
        return lease_result(command, report)
    if report.get("state") == "already_bound":
        # The generation already names this caller's session, so an authorized apply would write
        # nothing: the next action is the lane's status, as it is for every passing transition.
        return lease_result(command, report)
    if isinstance(request, RebindRequest):
        # Recording the caller's binding is the holder's decision, so a passing preview asks for
        # it before the exact authorized apply it names is run.
        report = report | {"user_decision_required": True}
    return lease_result(
        command, report, next_action=shlex.join(_apply_argv(command, root, given, authorization))
    )


def _apply_argv(
    command: str, root: Path, given: dict[str, object], authorization: list[str]
) -> list[str]:
    """The exact request that applies the four coordinates the preview admitted."""
    flags = [
        part for name in _COORDINATES for part in (f"--{name.replace('_', '-')}", str(given[name]))
    ]
    return [
        "ethos",
        *command.split(),
        *flags,
        *authorization,
        "--root",
        root.as_posix(),
        "--apply",
    ]


def renew_lease(root: Path, request: RenewRequest) -> EthosResult:
    """Renew one exact unexpired local Lease generation; a preview reads the current one."""
    return _current_lease("lane lease renew", root, request)


def resume_lease(root: Path, request: ResumeRequest) -> EthosResult:
    """Resume an expired Lease for the same holder and generation; a preview reads it."""
    return _current_lease("lane lease resume", root, request)


def reacquire_lane_lease(root: Path, request: ReacquireRequest) -> EthosResult:
    """Derive or acquire missing coordination without changing retained content.

    A passing preview asks a person to decide on the acquisition it derived.
    """
    fields = request.model_dump(exclude={"expect_head"})
    report = reacquire_lease(root=root, expect_head=request.expect_head or "", **fields)
    decision = not request.apply and report["verdict"] == "pass"
    return lane_result(
        "lane lease reacquire",
        report | {"user_decision_required": decision},
        diagnostics=_diagnostics(report),
        data=report,
    )


def rebind_lane_lease(root: Path, request: RebindRequest) -> EthosResult:
    """Record the caller's binding on one unbound generation; an already-bound one is a no-op."""
    return _current_lease("lane lease rebind", root, request)


def _revoke_coordinate_gaps(given: dict[str, object]) -> list[str]:
    """Refuse coordinates that name no Lease generation before the strict model rejects them.

    An empty branch or expiry, or a generation below one, is no coordinate at all; a holder ref
    that is not four segments is not a holder. Each is named by its registered code, so the
    command reports a refusal instead of a contract failure, and one refusal names every one
    of them that applies.
    """
    gaps = []
    try:
        HolderRef.parse(str(given["holder_ref"]))
    except ValueError:
        gaps.append("holder_ref_invalid")
    if (
        not str(given["branch"] or "")
        or not str(given["expires_at"] or "")
        or not isinstance(given["generation"], int)
        or given["generation"] < 1
    ):
        gaps.append("lease_coordinates_required")
    return gaps


def revoke_lane_lease(root: Path, request: RevokeRequest) -> EthosResult:
    """Delete one exact expired Lease row whose Work Lane ref is absent."""
    given = request.model_dump(include=set(_COORDINATES))
    gaps = _revoke_coordinate_gaps(given)
    if gaps:
        refusal = {
            "verdict": "block",
            "state": "blocked",
            "branch": request.branch or "",
            "lease": {},
            "required_gaps": gaps,
        }
        return lease_result("lane lease revoke", refusal)
    operation = LeaseOperationRequest(operation="revoke", **given, apply=request.apply)
    report = execute_lease_revoke(root=root, request=operation)
    if request.apply or report["verdict"] != "pass":
        return lease_result("lane lease revoke", report)
    return lease_result(
        "lane lease revoke",
        report,
        next_action=shlex.join(_apply_argv("lane lease revoke", root, given, [])),
    )


def parse_cause(error: ValueError) -> str:
    """Name a parse refusal by its registered code, by its first shape error, or by its class.

    A semantic refusal states its code as its whole message, and that code is what the reader
    acts on; the set of those codes is `contracts.semantic`'s, so this reader keeps no copy. A
    validator's own code reaches a pydantic error wrapped as `Value error, <code>` and is read
    back out of the message. A shape error names its position; an extra key is the one position
    that holds an input key, so it is reported without one.
    """
    read = getattr(error, "errors", None)
    found = read() if callable(read) else []
    if not found:
        message = str(error).strip()
        return message if message in parse_refusals() else type(error).__name__
    first = found[0]
    kind = _semantic_code(str(first.get("msg") or "")) or str(
        first.get("type") or type(error).__name__
    )
    location = ".".join(str(part) for part in (first.get("loc") or ()))
    return kind + (f" at {location}" if location and kind != "extra_forbidden" else "")


def _semantic_code(message: str) -> str:
    """Return the registered code a validator's refusal carries, or none."""
    named = message.removeprefix("Value error, ").strip()
    return named if named in parse_refusals() else ""


def take_over_lease(root: Path, request: TakeoverRequest) -> EthosResult:
    """Apply one accepted exact-CAS Lease takeover under the Attestation that authorizes it."""
    try:
        authorization = Attestation.model_validate_json(
            request.authorization.read_text(encoding="utf-8")
        )
    except (OSError, ValueError) as error:
        # A path this caller cannot read or parse is a refusal, not an exception at the command
        # boundary: the gap names the authorization, and the diagnostic says which kind it is. An
        # OS error's own message holds the path, which no result prints; its errno names it, and a
        # validation error is named by its first type and location, never by the input it echoes.
        # The exception's own class is kept beside that, so the caller sees which failure it was.
        unreadable = isinstance(error, OSError)
        if unreadable:
            cause = os_error_gap("lease_takeover_authorization_unaccepted", error)
        else:
            cause = parse_cause(error)
        refusal = {
            "verdict": "block",
            "state": "blocked",
            "branch": str(request.branch or ""),
            "lease": {},
            "required_gaps": ["lease_takeover_authorization_unaccepted"],
            "diagnostics": [
                {
                    "kind": "authorization_unreadable"
                    if unreadable
                    else "authorization_unparsable",
                    "message": cause,
                    "error": type(error).__name__,
                }
            ],
        }
        return lease_result("lane lease takeover", refusal)
    fields = request.model_dump(exclude={"authorization"})
    takeover = LeaseTakeoverRequest(authorization=authorization, **fields)
    return lease_result("lane lease takeover", execute_lease_takeover(root=root, request=takeover))


def transfer_lease(root: Path, request: TransferRequest) -> EthosResult:
    """Transfer one exact local Lease generation to a new holder."""
    transfer = LeaseOperationRequest(operation="transfer", **request.model_dump())
    return lease_result(
        "lane handoff transfer", execute_lease_operation(root=root, request=transfer)
    )


def export_handoff(root: Path, request: ExportRequest) -> EthosResult:
    """Export content-addressed Git and context state for another common directory."""
    export = CrossHostHandoffExportRequest(root=root.as_posix(), **request.model_dump())
    return lease_result("lane handoff export", export_cross_host_handoff(export))


def import_handoff(root: Path, request: ImportRequest) -> EthosResult:
    """Import a verified package and create destination-local coordination."""
    package = CrossHostHandoffImportRequest(root=root.as_posix(), **request.model_dump())
    return lease_result("lane handoff import", import_cross_host_handoff(package))


def revoke_handoff_source(root: Path, request: RevokeSourceRequest) -> EthosResult:
    """Revoke the exact source Lease after destination acknowledgement."""
    revocation = CrossHostHandoffSourceRevocationRequest(
        root=root.as_posix(), **request.model_dump()
    )
    return lease_result("lane handoff revoke-source", revoke_cross_host_source(revocation))
