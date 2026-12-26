"""Publish a rebuilt history step by step, each step being one publication of today's kind."""

import shlex
from pathlib import Path
from typing import TYPE_CHECKING

from ethos.adapters.mutation.publication.rebuilt import rebuilt_steps
from ethos.adapters.mutation.publication.rebuilt import unpublished
from ethos.adapters.repo.git import current_head
from ethos.application.publication.operation import project_publication
from ethos.application.publication.operation import publishing
from ethos.application.publication.request_gaps import request_envelope_gaps
from ethos.contracts.codes.gaps import repair_for
from ethos.contracts.operations.publish import PublishRequest
from ethos.contracts.outcome import outcome_of
from ethos.normalization.coercion import string_mapping
from ethos.repository.release.configuration import release_config
from ethos.repository.release.publication import publication_topology
from ethos.repository.release.publication import select_publication_peers
from ethos.repository.release.publication import topology_remotes
from ethos.result import EthosResult

if TYPE_CHECKING:
    from collections.abc import Collection


@publishing
def publish_rebuilt(root: Path, request: PublishRequest) -> EthosResult:
    """Run `publish.rebuild.probe` and `publish.rebuild.apply`; only `invoke` calls it.

    Every step derives one request and applies it by its receipt, so each push is recorded before
    the next. A refused step ends the run with its own result; the same command, run again,
    continues with what the peers lack. Nothing is sent before the branches could be.
    """
    head = current_head(root)
    try:
        steps = rebuilt_steps(root, str(request.rebuild))
    except ValueError as error:
        outcome = outcome_of(error)
        return EthosResult(
            command="publish",
            verdict=outcome.verdict,
            state=_state_for(outcome.verdict),
            required_gaps=outcome.gaps,
        )
    declared = topology_remotes(publication_topology(root, release_config(root)))
    remotes, unknown = select_publication_peers(declared, request.peer_ids)
    missing, held = unpublished(root, remotes, steps)
    ready = _published(root, request, steps[-1], tuple(remotes), head, apply=False)
    gaps = (*unknown, *_request_gaps(request, head), *held, *ready.required_gaps)
    if refused := _refused(ready, gaps):
        return refused
    for step in steps if request.apply else ():
        behind = tuple(peer for peer, refs in missing.items() if refs & step.keys())
        if not behind:
            continue
        result = _published(root, request, step, behind, head, apply=True)
        if result.verdict != "pass":
            return result
        for refs in missing.values():
            refs.difference_update(step)
    return _report(root, request, head, {peer: len(refs) for peer, refs in missing.items()})


def _request_gaps(request: PublishRequest, head: str) -> list[str]:
    """Name what the request itself lacks before anything is sent."""
    return request_envelope_gaps(
        apply=request.apply,
        authorize=request.authorize,
        expect_head=request.expect_head,
        current_head=head,
    )


def _state_for(verdict: str) -> str:
    """Return the state a halted publish reports for the verdict it carries."""
    return "unknown" if verdict == "unknown" else "blocked"


def _halted(ready: EthosResult, gaps: Collection[str]) -> EthosResult:
    """Stop before the first push: name each gap and its owner's repair, never a foreign step."""
    verdict = "unknown" if ready.verdict == "unknown" else "block"
    named = tuple(dict.fromkeys(gaps))
    return ready.replace(
        verdict=verdict,
        state=_state_for(verdict),
        required_gaps=named,
        next_action=next((found for gap in named if (found := repair_for(gap))), ""),
    )


def _refused(ready: EthosResult, gaps: tuple[str, ...]) -> EthosResult | None:
    """Return what stops the run before its first push, or None when nothing does."""
    if not gaps:
        return None if ready.verdict == "pass" else ready
    return _halted(ready, gaps)


def _published(
    root: Path,
    request: PublishRequest,
    refs: Collection[str],
    peers: tuple[str, ...],
    head: str,
    *,
    apply: bool,
) -> EthosResult:
    """Derive the request of one step and, to apply it, replay its receipt."""
    step = PublishRequest(
        rebuild=request.rebuild,
        target_refs=tuple(refs),
        peer_ids=peers,
        probe_remote=True,
        expect_head=head,
    )
    derived = project_publication(root, step)
    if derived.verdict != "pass" or not apply:
        return derived
    receipt = string_mapping(derived.data["request_receipt"])
    replay = PublishRequest(
        receipt=str(receipt["path"]),
        receipt_sha256=str(receipt["sha256"]),
        apply=True,
        authorize=True,
        expect_head=head,
    )
    return project_publication(root, replay)


def _report(root: Path, request: PublishRequest, head: str, missing: dict[str, int]) -> EthosResult:
    peers = [item for peer in request.peer_ids for item in ("--peer", peer)]
    command = ["ethos", "publish", "--rebuild", str(request.rebuild), *peers]
    command += ["--apply", "--authorize", "--expect-head", head, "--root", str(root), "--json"]
    left = any(missing.values())
    return EthosResult(
        command="publish",
        verdict="pass",
        state="ready_to_publish" if left else "published",
        summary={"mode": "rebuild", "source_head": head, "missing_refs": missing},
        next_action=shlex.join(command) if left else "",
    )
