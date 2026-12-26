"""Select one catalog operation for a request, and run the one implementation it maps to.

`select_operation` validates a request against its command's model and selects the one operation
its set fields choose, or returns the refusal every transport reports. `invoke` runs the selected
operation's implementation, the function `IMPLEMENTATIONS` names for it or else for its command,
so the CLI, the SDK and MCP run one body for one request and a refused request runs nothing. Only
`invoke` calls an implementation: one imported directly skips the selection and the failure
normalization. An implementation never reads standard input: the transport reads it and `invoke`
hands the text on through `standard_input`.
"""

from collections.abc import Mapping
from contextvars import ContextVar
from dataclasses import dataclass
from importlib import import_module
from pathlib import Path

from pydantic import ValidationError

from ethos.adapters.actor import invocation_actor
from ethos.application.invocation import application_result
from ethos.contracts.operations.catalog import COMMANDS
from ethos.contracts.operations.declaration import CommandRequest
from ethos.contracts.operations.declaration import Operation
from ethos.result import EthosResult

_LAND = "ethos.application.land.operation"
_PUBLISH = "ethos.application.publication.operation"
_PROVE = "ethos.application.proof.operation"
_ADOPT = "ethos.application.adoption"
_ATTESTATION = "ethos.application.attestation"
_HOOK = "ethos.application.hook"
_LIFECYCLE = "ethos.application.lane.lifecycle"
_REPAIR = "ethos.application.lane.repair"
_RETIRE = "ethos.application.lane.retirement"
_LEASE = "ethos.application.lane.lease"
# Each implementation, `(root, request) -> EthosResult`, keyed by an operation ID or by a command
# whose every operation without a row of its own shares it; a shared body reads only the fields of
# its own operations.
IMPLEMENTATIONS = {
    "status": "ethos.application.inspection:inspect_status",
    "plan": "ethos.application.plan:compile_transition_plan",
    "prove": f"{_PROVE}:prove_governed",
    "proof.readiness": f"{_PROVE}:prove_readiness",
    "proof.host": f"{_PROVE}:prove_on_host",
    "land": f"{_LAND}:land_on_candidate",
    "land.closeout.preview": f"{_LAND}:close_out",
    "land.closeout.apply": f"{_LAND}:close_out",
    "land.release.preview": f"{_LAND}:release_accepted_head",
    "land.release.apply": f"{_LAND}:release_accepted_head",
    "land.retag.preview": f"{_LAND}:move_release_tags",
    "land.retag.apply": f"{_LAND}:move_release_tags",
    "publish": f"{_PUBLISH}:project_publication",
    "publish.readiness": f"{_PUBLISH}:report_readiness",
    "publish.hosted.observe": f"{_PUBLISH}:observe_hosted",
    "publish.rebuild.probe": "ethos.application.publication.rebuilt:publish_rebuilt",
    "publish.rebuild.apply": "ethos.application.publication.rebuilt:publish_rebuilt",
    "adopt": f"{_ADOPT}:adopt_existing",
    "adopt.create.preview": f"{_ADOPT}:form_repository",
    "adopt.create.apply": f"{_ADOPT}:form_repository",
    "adopt.evolve-starter.preview": f"{_ADOPT}:propose_starter_evolution",
    "adopt.exit.preview": f"{_ADOPT}:leave_ethos",
    "adopt.exit.apply": f"{_ADOPT}:leave_ethos",
    "attestation record": f"{_ATTESTATION}:record_attestation",
    "attestation query": f"{_ATTESTATION}:query_attestations",
    "attestation release": f"{_ATTESTATION}:release_attestation_member",
    "forge target": "ethos.application.forge:read_forge_target",
    "forge job show": "ethos.application.forge:show_forge_job",
    "forge job retry": "ethos.application.forge:retry_forge_job",
    "host run": "ethos.application.host:run_host_command",
    "host status": "ethos.application.host:inspect_host_queue",
    "hook admit": f"{_HOOK}.admission:admit_write",
    "hook commit-range": f"{_HOOK}.admission:admit_commit_range",
    "hook ref-update": f"{_HOOK}.admission:admit_ref_update",
    "hook ref-transaction": f"{_HOOK}.admission:admit_ref_transaction",
    "hook bind-trust": f"{_HOOK}.commit_trust:bind_commit_trust",
    "hook install": f"{_HOOK}.installation:install_hook_runtime",
    "hook retire-supply": f"{_HOOK}.installation:retire_host_supply",
    "hook retire-records": "ethos.application.retention:retire_records",
    "lane status": f"{_LIFECYCLE}:inspect_lane_status",
    "lane housekeeping": f"{_LIFECYCLE}:keep_lane_house",
    "lane candidate": f"{_LIFECYCLE}:bootstrap_lane_candidate",
    "lane.candidate.refresh.preview": f"{_LIFECYCLE}:refresh_lane_candidate",
    "lane.candidate.refresh.apply": f"{_LIFECYCLE}:refresh_lane_candidate",
    "lane.candidate.materialize.preview": f"{_LIFECYCLE}:materialize_lane_candidate",
    "lane.candidate.materialize.apply": f"{_LIFECYCLE}:materialize_lane_candidate",
    "lane prewrite": "ethos.application.lane.admission:admit_lane_write",
    "lane start": f"{_LIFECYCLE}:start_lane",
    "lane refresh-base": f"{_LIFECYCLE}:refresh_lane_base",
    "lane archive-change": f"{_LIFECYCLE}:archive_lane_change",
    "lane project": f"{_REPAIR}:project_lane",
    "lane format": f"{_REPAIR}:format_lane",
    "lane repair-paradigm": f"{_REPAIR}:repair_lane_paradigm",
    "lane upgrade-from": f"{_REPAIR}:derive_lane_upgrade_from",
    "lane trust-commit-signer": f"{_REPAIR}:trust_lane_signer",
    "lane repair-signature": f"{_REPAIR}:repair_lane_signature",
    "lane.repair-signature.census": f"{_REPAIR}:count_lane_identity",
    "lane.repair-signature.rebuild.preview": f"{_REPAIR}:judge_lane_rebuild",
    "lane.repair-signature.rebuild.apply": f"{_REPAIR}:apply_lane_rebuild",
    "lane.repair-signature.rollback.preview": f"{_REPAIR}:undo_lane_rebuild",
    "lane.repair-signature.rollback.apply": f"{_REPAIR}:undo_lane_rebuild",
    "lane restore-accepted": f"{_REPAIR}:restore_lane_accepted",
    "lane redact private-addresses": f"{_REPAIR}:redact_lane_peers",
    "lane retire abandon": f"{_RETIRE}:derive_abandonment",
    "lane.retire.abandon.receipt.preview": f"{_RETIRE}:abandon_by_receipt",
    "lane.retire.abandon.receipt.apply": f"{_RETIRE}:abandon_by_receipt",
    "lane retire recover": f"{_RETIRE}:recover_retirement",
    "lane retire absorbed-ref": f"{_RETIRE}:retire_absorbed",
    "lane retire superseded": f"{_RETIRE}:retire_superseded",
    "lane retire landed": f"{_RETIRE}:retire_landed",
    "lane lease renew": f"{_LEASE}:renew_lease",
    "lane lease resume": f"{_LEASE}:resume_lease",
    "lane lease reacquire": f"{_LEASE}:reacquire_lane_lease",
    "lane lease takeover": f"{_LEASE}:take_over_lease",
    "lane lease rebind": f"{_LEASE}:rebind_lane_lease",
    "lane lease revoke": f"{_LEASE}:revoke_lane_lease",
    "lane handoff transfer": f"{_LEASE}:transfer_lease",
    "lane handoff export": f"{_LEASE}:export_handoff",
    "lane handoff import": f"{_LEASE}:import_handoff",
    "lane handoff revoke-source": f"{_LEASE}:revoke_handoff_source",
    "release accept": "ethos.application.land.release_acceptance:accept_release",
}
# The text the transport read from standard input for the running invocation, or empty.
_STANDARD_INPUT: ContextVar[str] = ContextVar("ethos_standard_input", default="")


@dataclass(frozen=True, slots=True)
class Selected:
    """The operation a request selects, with the validated request it runs."""

    operation: Operation
    request: CommandRequest


@dataclass(frozen=True, slots=True)
class Refused:
    """The result of a request that selects no operation; nothing ran."""

    result: EthosResult


def usage_refusal(
    command: str,
    gaps: tuple[str, ...],
    data: Mapping[str, object],
    *,
    message: str = "",
) -> EthosResult:
    """Return the result of a request that names no operation or misuses its command."""
    help_argv = "ethos --help" if command == "ethos" else f"ethos {command} --help"
    return EthosResult(
        command=command,
        verdict="block",
        state="usage_refused",
        required_gaps=gaps,
        diagnostics=(
            (
                {
                    "severity": "error",
                    "code": gaps[0].partition(":")[0],
                    "message": message,
                },
            )
            if message
            else ()
        ),
        next_action=f"Choose one operation and its fields from `{help_argv}`.",
        data=dict(data),
    )


def select_operation(
    command: str, fields: Mapping[str, object] | CommandRequest
) -> Selected | Refused:
    """Select the operation a request's set fields choose, or return the refusal of the request."""
    declared = COMMANDS[command]
    if isinstance(fields, declared.request):
        request = fields
    else:
        try:
            request = declared.request.model_validate(dict(fields))
        except ValidationError as error:
            usage = [f"{'.'.join(map(str, item['loc']))}: {item['msg']}" for item in error.errors()]
            return Refused(
                usage_refusal(command, (f"command_usage_invalid:{command}",), {"usage": usage})
            )
    selection = declared.select(declared.present(request))
    if selection.operation is None:
        return Refused(usage_refusal(command, selection.gaps, {"selection": selection.detail}))
    return Selected(selection.operation, request)


def standard_input() -> str:
    """Return the text the transport read from standard input for this invocation, or empty."""
    return _STANDARD_INPUT.get()


def invoke(
    command: str,
    root: Path,
    fields: Mapping[str, object] | CommandRequest,
    *,
    stdin: str = "",
    actor: str | None = None,
) -> EthosResult:
    """Select one request's operation and run its implementation, or return the refusal unchanged.

    A mapping's `root` entry is dropped only when it is the `root` argument itself, as an SDK
    function's `locals()` passes it, so a caller's stray `root` key is still refused. Selection is
    pure and runs outside the failure normalization, which wraps the implementation alone. The
    implementation reads `stdin`, the text a transport read for it, through `standard_input`.
    A given `actor` is the executor's identity for this invocation and its children; none leaves
    the declared fallback in place.
    """
    if isinstance(fields, Mapping) and fields.get("root") is root:
        fields = {name: value for name, value in fields.items() if name != "root"}
    chosen = select_operation(command, fields)
    if isinstance(chosen, Refused):
        return chosen.result
    target = IMPLEMENTATIONS.get(chosen.operation.id) or IMPLEMENTATIONS[command]
    module, _separator, name = target.partition(":")
    implementation = getattr(import_module(module), name)
    # Every invocation sets its own input, so no earlier invocation's text reaches this one.
    _STANDARD_INPUT.set(stdin)
    with invocation_actor(actor):
        return application_result(command)(implementation)(root, chosen.request)
