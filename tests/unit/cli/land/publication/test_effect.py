"""Exact peer publication effects and transport parity."""

import asyncio
import itertools
from contextlib import redirect_stdout
from datetime import UTC
from datetime import datetime
from io import StringIO
from pathlib import Path
from unittest.mock import Mock

import pytest
from fastmcp import Client

import ethos.adapters.mutation.proof as proof_owner
import ethos.adapters.mutation.publication.attestation as publication_attestation
import ethos.adapters.mutation.publication.execution as publication_execution
import ethos.adapters.mutation.publication.observation as publication_observation
from ethos.adapters.admission.publication import push_admission_report
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.git_object import observe_git_object
from ethos.adapters.repo.git_object import zero_oid
from ethos.adapters.store.state.schema import local_state_root
from ethos.application.publication.operation import publish_repository
from ethos.contracts.plan import TransitionPlan
from ethos.contracts.publication import GitObjectSignature
from ethos.contracts.publication import PublicationEffect
from ethos.contracts.publication import PublicationSource
from ethos.contracts.publication import PublicationTarget
from ethos.contracts.publication import PublicationUpdate
from ethos.contracts.publication import compile_publication_plan
from ethos.contracts.publication import publication_effect_from_plan
from ethos.contracts.semantic import Facts
from ethos.contracts.value import mutable_json
from ethos.surface.mcp.server import create_server
from tests.support.governed_repository import apply_accepted_closeout
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import git
from tests.support.governed_repository import write_active_commitment
from tests.support.proof import seed_executed_proof
from tests.support.runtime_scenarios import install_fixture_hook_runtime
from tests.unit.cli.land.publication.support import PROPOSAL_REF
from tests.unit.cli.land.publication.support import apply_receipt
from tests.unit.cli.land.publication.support import branch_publication
from tests.unit.cli.land.publication.support import branch_publication_fixture
from tests.unit.cli.land.publication.support import proposal_ref


@pytest.mark.parametrize("selected_peer", ["", "gitlab", "github"])
def test_unfinished_review_reaches_native_pre_push_and_receipt_without_product_proof(
    tmp_path: Path, selected_peer: str
) -> None:
    """Official unfinished intent can enter review without closing accepted truth."""
    repo, remotes, accepted = branch_publication_fixture(
        tmp_path, source_branch="work/review", proof=False
    )
    write_active_commitment(repo, change_id="review-work")
    head = commit_fixture(repo, "docs: declare an unfinished review")
    install_fixture_hook_runtime(repo)
    assert set(git(repo, "remote").splitlines()) == set(remotes)
    selection = ("--peer", selected_peer) if selected_peer else ()

    report = push_admission_report(
        root=repo,
        target_ref=PROPOSAL_REF,
        pushed_head=head,
        remote_head="0" * 40,
        remote_name=selected_peer or "gitlab",
    )
    dry_run = branch_publication(repo, head, *selection)
    cwd = Path.cwd()
    with redirect_stdout(StringIO()) as output:
        direct_preview = publish_repository(
            repo,
            target_refs=(PROPOSAL_REF,),
            probe_remote=True,
            expect_head=head,
            peer_ids=(selected_peer,) if selected_peer else (),
        ).to_dict()
    assert not output.getvalue()
    assert Path.cwd() == cwd
    for key in ("verdict", "state", "required_gaps", "next_action"):
        assert direct_preview[key] == dry_run[key]
    assert direct_preview["data"]["transition_plan"] == dry_run["data"]["transition_plan"]
    receipt = dry_run["data"]["request_receipt"]
    # A publication request never applies as a retirement: the argv must say what it deletes.
    refused = apply_receipt(repo, receipt, head, blocked=True, retire=True)
    assert "remote_publication_receipt_retire_mismatch" in refused["required_gaps"]
    assert {proposal_ref(remote) for remote in remotes.values()} == {""}
    applied = apply_receipt(repo, receipt, head)

    assert report["verdict"] == "pass"
    assert applied["state"] == "published"
    assert {peer_id: proposal_ref(remote) for peer_id, remote in remotes.items()} == {
        peer_id: head if not selected_peer or peer_id == selected_peer else ""
        for peer_id in remotes
    }
    assert git(repo, "rev-parse", "dev") == accepted
    assert "- [ ]" in (repo / "openspec/changes/review-work/tasks.md").read_text()


@pytest.mark.parametrize(
    ("object_format", "peer_ids", "interrupted"),
    [("sha1", ("gitlab", "github"), False), ("sha256", ("gitlab",), True)],
)
def test_publish_branch_dry_run_and_apply_share_one_plan_and_attestation(
    tmp_path: Path,
    object_format: str,
    peer_ids: tuple[str, ...],
    monkeypatch: pytest.MonkeyPatch,
    *,
    interrupted: bool,
) -> None:
    repo, remotes, head = branch_publication_fixture(
        tmp_path, object_format=object_format, peer_ids=peer_ids
    )
    dry_run = branch_publication(repo, head)
    effect = dry_run["data"]["remote_effect"]
    assert len(effect["source"]["object_oid"]) == (40 if object_format == "sha1" else 64)
    assert {target["id"] for target in effect["targets"]} == set(peer_ids)
    assert {update["expected"] for target in effect["targets"] for update in target["updates"]} == {
        "0" * len(head)
    }
    receipt = dry_run["data"]["request_receipt"]
    assert Path(receipt["path"]).parent == local_state_root(repo) / "requests" / "publication"
    plan = TransitionPlan.model_validate_json(Path(receipt["path"]).read_bytes())
    assert (dry_run["verdict"], plan.verdict, plan.effect["operation"]) == (
        "pass",
        "pass",
        "git.ref.compare-and-swap",
    )
    assert {proposal_ref(remote) for remote in remotes.values()} == {""}

    if interrupted:
        failure = Mock(side_effect=RuntimeError("interrupted"))
        with monkeypatch.context() as patch:
            patch.setattr(publication_attestation, "record_attestations", failure)
            with pytest.raises(RuntimeError, match="interrupted"):
                apply_receipt(repo, receipt, head)
    else:

        async def apply_through_mcp():
            async with Client(create_server(repo)) as client:
                arguments = {
                    "receipt": receipt["path"],
                    "receipt_sha256": receipt["sha256"],
                    "apply": True,
                    "expect_head": head,
                }
                denied = await client.call_tool("publish", arguments)
                assert "authorization_required" in denied.structured_content["required_gaps"]
                assert {proposal_ref(peer) for peer in remotes.values()} == {""}
                result = await client.call_tool("publish", arguments | {"authorize": True})
                return result.structured_content

        direct = asyncio.run(apply_through_mcp())
        assert direct["data"]["transition_plan"] == dry_run["data"]["transition_plan"]
    assert {proposal_ref(remotes[peer]) for peer in peer_ids} == {head}
    applied = apply_receipt(repo, receipt, head)
    set_root, selected = read_attestation_set(repo)
    effects = [item for item in selected if item.predicate == "publication:remote-effect"]
    attestation = effects[0]
    assert applied["state"] == "published"
    assert applied["data"]["remote_effect"]["attestation"]["set_root"] == set_root
    assert mutable_json(attestation.payload.body["plan"]) == applied["data"]["transition_plan"]
    assert len(effects) == (1 if interrupted else 2)
    assert all(item.payload.body["state"] == "applied" for item in effects)
    assert all(
        item["state"] == "already_applied" for item in applied["data"]["remote_effect"]["attempts"]
    )
    assert {proposal_ref(remotes[peer]) for peer in peer_ids} == {head}


@pytest.mark.parametrize("active_change", [False, True])
def test_publish_applies_each_peers_multi_ref_set_atomically(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, active_change: bool
) -> None:
    """Incomplete delivery intent does not split source or peer acceptance."""
    repo, remotes, old = branch_publication_fixture(tmp_path)
    (repo / "notes").mkdir(exist_ok=True)
    (repo / "notes/accepted.txt").write_text("accepted projection\n", encoding="utf-8")
    if active_change:
        write_active_commitment(repo, change_id="delivery-work")
    head = commit_fixture(repo, "chore: prepare the accepted projection")
    seed_executed_proof(repo, head)
    apply_accepted_closeout(repo, old, head)
    git(repo, "update-ref", "refs/heads/main", head)
    proof_reads = Mock(wraps=proof_owner.proof_for_repository_transition)
    monkeypatch.setattr(proof_owner, "proof_for_repository_transition", proof_reads)
    network = Mock(wraps=publication_observation.git.run_network_git)
    monkeypatch.setattr(publication_observation.git, "run_network_git", network)
    dry_run = branch_publication(
        repo, head, "--ref", "refs/heads/dev", target_ref="refs/heads/main"
    )
    assert proof_reads.call_count == 1
    assert [call.args[1:] for call in network.call_args_list if call.args[1] == "ls-remote"] == [
        ("ls-remote", remote, "refs/heads/main", "refs/heads/dev")
        for remote in ("gitlab", "github")
    ]
    receipt = dry_run["data"]["request_receipt"]
    targets = dry_run["data"]["remote_effect"]["targets"]
    reports = dry_run["data"]["push_admission"]
    main_reports = [
        r["commit_policy_admission"] for k, r in reports.items() if k.endswith(":refs/heads/main")
    ]
    assert {(r["baseline_source"], r["baseline_commit"]) for r in main_reports} == {
        ("accepted_effect", head)
    }
    assert {target["id"] for target in targets} == {"gitlab", "github"}
    assert all(
        {update["target_ref"] for update in target["updates"]}
        == {"refs/heads/main", "refs/heads/dev"}
        for target in targets
    )

    hook = remotes["github"] / "hooks/pre-receive"
    hook.parent.mkdir(parents=True, exist_ok=True)
    hook.write_text(
        '#!/bin/sh\nwhile read old new ref; do [ "$ref" = refs/heads/main ] && exit 1; done\n',
        encoding="utf-8",
    )
    hook.chmod(0o755)

    admissions = Mock(wraps=publication_execution.push_admission_report)
    monkeypatch.setattr(publication_execution, "push_admission_report", admissions)
    clock = itertools.count(step=30.0)
    monkeypatch.setattr(publication_execution, "monotonic", lambda: next(clock))
    blocked = apply_receipt(repo, receipt, head, blocked=True)
    assert admissions.call_count == 8  # Four preflight refs, then two per peer.
    pushes = [call for call in network.call_args_list if "push" in call.args]
    # Each push covers transfer plus twice the 30 s admission its hook repeats.
    assert pushes
    assert {call.kwargs["timeout"] for call in pushes} == {180.0}
    assert proof_reads.call_count == 5  # One CLI observation, preflight and two peer boundaries.
    assert (
        blocked["data"]["remote_effect"]["partial_effects"],
        blocked["required_gaps"],
    ) == (
        {"applied_peers": ["gitlab"], "failed_peer": "github", "pending_peers": []},
        ["publication_push_failed:github:github"],
    )
    assert git(remotes["github"], "rev-parse", "refs/heads/dev") == old
    assert git(remotes["github"], "for-each-ref", "--format=%(objectname)", "refs/heads/main") == ""

    hook.unlink()
    recovered = apply_receipt(repo, receipt, head)
    assert admissions.call_count == 16  # Recovery repeats only its current boundaries.
    assert proof_reads.call_count == 9  # Recovery must freshly observe the same boundaries.
    assert recovered["state"] == "published"
    assert recovered["data"]["remote_effect"]["attempts"][0]["state"] == "already_applied"
    for remote in remotes.values():
        assert git(remote, "rev-parse", "refs/heads/dev", "refs/heads/main").split() == [head, head]
        if active_change:
            assert "- [ ]" in git(remote, "show", f"{head}:openspec/changes/delivery-work/tasks.md")


def _drafted(repo: Path, head: str) -> tuple[TransitionPlan, Facts]:
    """Return one admitted proposal plan and the facts it was compiled from."""
    dry_run = branch_publication(repo, head)
    plan = TransitionPlan.model_validate_json(
        Path(dry_run["data"]["request_receipt"]["path"]).read_bytes()
    )
    return plan, Facts(**{**plan.facts, "observed_at": datetime.now(UTC)})


def _with_prior(plan: TransitionPlan, facts: Facts, prior: dict[str, object]) -> TransitionPlan:
    """Compile the same effect with other prior attestations, as a caller could not re-seal."""
    return compile_publication_plan(
        commitment=None,
        facts=facts,
        effect=publication_effect_from_plan(plan),
        prior_attestations=prior,
    )


def _tag_source(repo: Path, head: str) -> tuple[PublicationSource, str]:
    """Sign one release tag and return its exact recorded identity."""
    git(repo, "tag", "-s", "-m", "release", "v9.9.9", head)
    oid = git(repo, "rev-parse", "v9.9.9")
    seen = observe_git_object(repo, oid, "annotated-tag")
    signature = seen["signature"]
    return (
        PublicationSource.model_validate(
            {
                "kind": seen["kind"],
                "object_oid": seen["object_oid"],
                "peeled_commit": seen["peeled_commit"],
                "tree_oid": seen["tree_oid"],
                # The model's own field set, not a second list of them: a field added to the
                # signature would otherwise be filled from its default here, and the identity
                # these cases compare against would no longer be what the observer reported.
                "signature": {key: signature[key] for key in GitObjectSignature.model_fields},
            }
        ),
        oid,
    )


def test_a_review_only_target_carries_no_proof_and_a_bound_one_is_refused(tmp_path: Path) -> None:
    """A proposal ref is admitted on its own object; a carried proof is not silently ignored."""
    repo, _remotes, head = branch_publication_fixture(tmp_path, proof=False)
    plan, facts = _drafted(repo, head)
    carried = _with_prior(plan, facts, {"proof": {"selection": "current_commitment", "id": "x"}})
    refused = publication_execution.apply_remote_publication_effect(root=repo, plan=carried)
    assert (refused["verdict"], refused["required_gaps"]) == (
        "block",
        ["publication_review_proof_unexpected"],
    )
    assert refused["partial_effects"]["applied_peers"] == []


def test_a_release_tag_without_its_bound_proof_is_refused(tmp_path: Path) -> None:
    """A release ref needs the proof its plan binds; an empty prior set is not admitted."""
    repo, _remotes, head = branch_publication_fixture(tmp_path, proof=False)
    _plan, facts = _drafted(repo, head)
    source, oid = _tag_source(repo, head)
    # `zero_oid` is the repository's encoding for an absent remote ref, derived at the repository's
    # native hash width (64 zeros under a sha256 fixture), not spelled as forty zeros: a literal
    # would not equal the observed null OID in a wide fixture, and `_peer_admission` would then emit
    # `publication_target_drift` from the fixture instead of naming the missing proof.
    target = PublicationTarget(
        id="github",
        remote="github",
        updates=(
            PublicationUpdate(target_ref="refs/tags/v9.9.9", expected=zero_oid(repo), desired=oid),
        ),
    )
    effect = PublicationEffect.compile(
        repository_common_dir=str(repo / ".git"), source=source, targets=(target,)
    )
    unproved = compile_publication_plan(
        commitment=None, facts=facts, effect=effect, prior_attestations={}
    )
    refused = publication_execution.apply_remote_publication_effect(root=repo, plan=unproved)
    # The fixture's tag is also refused at each peer; the authority's gap comes first, and the
    # whole list is pinned so a gap that silently drops out of the refusal is seen here. With the
    # absent ref encoded as the null OID, `release_tag_immutable` passes (the old value is the
    # absent object) and the next declaration check refuses the arbitrary `v9.9.9`, which is a real
    # gap and not the drift the fixture produced while `expected` named a commit the peer lacks.
    assert (refused["verdict"], refused["required_gaps"]) == (
        "block",
        [
            "publication_proof_binding_missing",
            "publication_ref_unavailable:tag:other:refs/tags/v9.9.9",
            "commit_range_trusted_baseline_required:refs/tags/v9.9.9",
            "release_tag_not_declared",
        ],
    )
    assert refused["partial_effects"]["applied_peers"] == []


def test_a_release_tag_that_moves_an_existing_tag_is_refused_as_immutable(
    tmp_path: Path,
) -> None:
    """A release ref that already names another object cannot move: immutability refuses it.

    This is the case the absent-ref test above stops covering: with the null OID the immutability
    check passes by design, so a regression that drops `release_tag_immutable` would be seen only
    here, where `expected` names a real peer object the prepared tag does not carry.
    """
    repo, _remotes, head = branch_publication_fixture(tmp_path, proof=False)
    _plan, facts = _drafted(repo, head)
    source, oid = _tag_source(repo, head)
    elsewhere = "1" * len(zero_oid(repo))
    target = PublicationTarget(
        id="github",
        remote="github",
        updates=(
            PublicationUpdate(target_ref="refs/tags/v9.9.9", expected=elsewhere, desired=oid),
        ),
    )
    effect = PublicationEffect.compile(
        repository_common_dir=str(repo / ".git"), source=source, targets=(target,)
    )
    unproved = compile_publication_plan(
        commitment=None, facts=facts, effect=effect, prior_attestations={}
    )

    refused = publication_execution.apply_remote_publication_effect(root=repo, plan=unproved)

    assert "release_tag_immutable" in refused["required_gaps"]
    assert refused["partial_effects"]["applied_peers"] == []


def test_a_source_whose_recorded_identity_differs_is_refused(tmp_path: Path) -> None:
    """Re-observed identity is compared with the plan's exact record, not with its OID alone."""
    repo, _remotes, head = branch_publication_fixture(tmp_path, proof=False)
    plan, facts = _drafted(repo, head)
    effect = publication_effect_from_plan(plan)
    drifted = effect.source.model_copy(
        update={
            "signature": effect.source.signature.model_copy(
                update={"principal": "someone-else@example.invalid"}
            )
        }
    )
    reshaped = PublicationEffect.compile(
        repository_common_dir=effect.repository_common_dir,
        source=drifted,
        targets=tuple(
            PublicationTarget(id=t.id, remote=t.remote, updates=tuple(t.updates))
            for t in effect.targets
        ),
    )
    forged = compile_publication_plan(
        commitment=None, facts=facts, effect=reshaped, prior_attestations={}
    )
    refused = publication_execution.apply_remote_publication_effect(root=repo, plan=forged)
    assert (refused["verdict"], refused["required_gaps"]) == (
        "block",
        ["publication_source_identity_drift"],
    )
    assert refused["partial_effects"]["applied_peers"] == []
