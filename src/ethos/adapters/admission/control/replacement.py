"""Independent verification admission for governance-control replacement."""

import hashlib
from collections.abc import Mapping
from typing import TYPE_CHECKING
from typing import cast

import ethos.adapters.repo.git as git
from ethos.adapters.admission.evidence.external import configured_verification_report
from ethos.adapters.admission.evidence.external import independent_verification_policy
from ethos.adapters.admission.evidence.external import repository_remote_url
from ethos.adapters.mutation.proof import proof_for_repository_transition
from ethos.adapters.repo.gate_policy import resolve_gate_policy
from ethos.adapters.repo.profile import historical_verification_policy
from ethos.contracts.semantic import canonical_json_digest
from ethos.contracts.verdict import report_verdict
from ethos.repository.profile import INVALID_PROFILE_ERROR

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.contracts.gates import Gate
    from ethos.repository.policy.gates import ResolvedGatePolicy

# The governance controls whose replacement needs independent verification. The catalog, its
# selection and every transport that runs a group entry are controls (widened 2026-11-09 with the
# owner's acknowledgement), as are the halves of the hook guards, the lane's write admission, the
# docs-registry gate's provider and every entry that writes or runs a caller's command.
CONTROL_PREFIXES = (
    ".ethos/",
    ".config/checks/",
    "system/",
    "tools/ci/",
    "src/ethos/contracts/",
    "src/ethos/measure.py",
    "src/ethos/adapters/",
    "src/ethos/application/attestation.py",
    "src/ethos/application/catalog.py",
    "src/ethos/application/console.py",
    "src/ethos/application/docs_registry.py",
    "src/ethos/application/forge.py",
    "src/ethos/application/hook/",
    "src/ethos/application/host.py",
    "src/ethos/application/invocation.py",
    "src/ethos/application/land/",
    "src/ethos/application/lane/",
    "src/ethos/application/peer_identity.py",
    "src/ethos/application/proof/",
    "src/ethos/application/redaction.py",
    "src/ethos/application/retention.py",
    "src/ethos/domain/source_budget/",
    "src/ethos/domain/status.py",
    "src/ethos/repository/adoption/",
    "src/ethos/repository/audit.py",
    "src/ethos/repository/context.py",
    "src/ethos/repository/policy/",
    "src/ethos/repository/profile.py",
    "src/ethos/repository/release/",
    "src/ethos/surface/cli/application.py",
    "src/ethos/surface/cli/catalog.py",
    "src/ethos/surface/cli/output.py",
    "src/ethos/surface/cli/root/",
    "src/ethos/surface/cli/root_binding.py",
    "src/ethos/surface/mcp/",
)


def control_replacement_report(
    *,
    candidate_root: Path,
    accepted_head: str,
    candidate_head: str,
    independent_verification_receipt: Path | None = None,
) -> dict[str, object]:
    """Observe control changes and apply exact committed verification policy."""
    changed = _changed_paths(candidate_root, accepted_head, candidate_head)
    changed_paths = changed or ()
    control_paths = tuple(sorted(path for path in changed_paths if _is_control_path(path)))
    required = changed is None or bool(control_paths)
    report: dict[str, object] = {
        "kind": "control_replacement_admission",
        "required": required,
        "accepted_head": accepted_head,
        "candidate_head": candidate_head,
        "changed_paths": list(changed_paths),
        "control_paths": list(control_paths),
        "subject": {},
        "verification_request": {},
        "independent_verification": {},
        "self_approval": False,
        "mints_authority": False,
        "verdict": "pass" if not required else "unknown",
        "required_gaps": [],
    }
    if changed is None:
        report["required_gaps"] = ["control_replacement_diff_unavailable"]
        return report
    if not control_paths:
        return report
    prior = _accepted_gate_policy(candidate_root, accepted_head)
    proposed = resolve_gate_policy(candidate_root, tree_ref=candidate_head, full=True)
    if proposed.gaps:
        report.update(verdict="block", required_gaps=list(proposed.gaps))
        return report
    changed_obligations = _changed_obligations(prior, proposed) if prior else ()
    accepted_policy = prior.projection if prior else {"gaps": [INVALID_PROFILE_ERROR]}
    floor: dict[str, object] = (
        {
            "accepted_policy_digest": canonical_json_digest(accepted_policy),
            "candidate_policy_digest": proposed.digest,
            "changed_obligations": list(changed_obligations),
            **({"accepted_policy": accepted_policy} if not prior or prior.gaps else {}),
        }
        if changed_obligations or not prior or prior.gaps
        else {}
    )
    subject, request, gaps = _verification_subject(
        candidate_root, accepted_head, candidate_head, control_paths, floor=floor
    )
    report.update(subject=subject, verification_request=request, required_gaps=gaps)
    if gaps:
        return report
    verification = _verification_report(
        root=candidate_root,
        accepted_head=accepted_head,
        candidate_head=candidate_head,
        request=request,
        receipt_path=independent_verification_receipt,
    )
    report["independent_verification"] = verification
    report["required_gaps"] = list(cast("list[str]", verification["required_gaps"]))
    report["verdict"] = report_verdict(verification)
    return report


def _accepted_gate_policy(root: Path, accepted_head: str) -> ResolvedGatePolicy | None:
    """Compile the accepted policy; one under a since-retired profile schema stays unreadable."""
    try:
        return resolve_gate_policy(root, tree_ref=accepted_head, full=True)
    except ValueError as error:
        if str(error) != INVALID_PROFILE_ERROR:
            raise
        return None


def _preserves_required_gate(prior: Gate, proposed: Gate) -> bool:
    """Keep the exact execution and verifier boundary, allowing only stronger scope."""
    refinable = {"cpu_reservation", "depends_on", "asset_classes", "dimensions", "trust_bearing"}
    return (
        prior.model_dump(mode="json", exclude=refinable)
        == proposed.model_dump(mode="json", exclude=refinable)
        and (not prior.trust_bearing or proposed.trust_bearing)
        and set(prior.depends_on) <= set(proposed.depends_on)
        and set(prior.asset_classes) <= set(proposed.asset_classes)
        and set(prior.dimensions) <= set(proposed.dimensions)
    )


def _changed_obligations(
    prior: ResolvedGatePolicy, proposed: ResolvedGatePolicy
) -> tuple[str, ...]:
    """Name prior gate and axis meanings that the candidate no longer preserves."""
    changed = [
        gate.id
        for gate in prior.gates
        if gate.policy == "required"
        and not any(_preserves_required_gate(gate, candidate) for candidate in proposed.gates)
    ]
    before, after = (policy.projection.get("owner") for policy in (prior, proposed))
    old_axes = before.get("code_correctness_map") if isinstance(before, Mapping) else None
    new_axes = after.get("code_correctness_map") if isinstance(after, Mapping) else None
    if isinstance(old_axes, Mapping):
        changed.extend(
            f"quality-axis:{axis}"
            for axis, gate in old_axes.items()
            if gate and (not isinstance(new_axes, Mapping) or new_axes.get(axis) != gate)
        )
    for field in ("quality_subjects", "quality_carrier_roles"):
        previous = before.get(field) if isinstance(before, Mapping) else None
        current = after.get(field) if isinstance(after, Mapping) else None
        if isinstance(previous, Mapping):
            changed.extend(
                f"{field}:{key}"
                for key, value in previous.items()
                if not isinstance(current, Mapping) or current.get(key) != value
            )
    return tuple(changed)


def _changed_paths(root: Path, accepted_head: str, candidate_head: str) -> tuple[str, ...] | None:
    completed = git.run_git(
        root,
        "diff",
        "--no-renames",
        "--name-only",
        f"{accepted_head}..{candidate_head}",
        check=False,
    )
    return (
        tuple(path for path in completed.stdout.splitlines() if path)
        if completed.returncode == 0
        else None
    )


def _is_control_path(path: str) -> bool:
    return path == ".gitattributes" or any(
        path == prefix or path.startswith(prefix) for prefix in CONTROL_PREFIXES
    )


def _verification_subject(
    root: Path,
    accepted_head: str,
    candidate_head: str,
    control_paths: tuple[str, ...],
    *,
    floor: dict[str, object],
) -> tuple[dict[str, object], dict[str, object], list[str]]:
    accepted_tree = git.git_stdout(root, "rev-parse", f"{accepted_head}^{{tree}}")
    candidate_tree = git.git_stdout(root, "rev-parse", f"{candidate_head}^{{tree}}")
    accepted_digest = _control_digest(root, accepted_head, control_paths)
    candidate_digest = _control_digest(root, candidate_head, control_paths)
    proof, gaps = proof_for_repository_transition(root, candidate_head)
    if not accepted_tree or not candidate_tree or not accepted_digest or not candidate_digest:
        return {}, {}, ["control_replacement_control_snapshot_unavailable"]
    if proof is None:
        return {}, {}, gaps
    subject = {
        "schema_version": 1,
        "kind": "control-replacement",
        "accepted": {
            "head": accepted_head,
            "tree": accepted_tree,
            "control_digest": accepted_digest,
        },
        "candidate": {
            "head": candidate_head,
            "tree": candidate_tree,
            "control_digest": candidate_digest,
            "proof": {
                "attestation": proof.id,
                "statement": canonical_json_digest(proof.payload.body),
                "plan": proof.plan_digest,
            },
        },
        "control_paths": list(control_paths),
        **({"verification_floor": floor} if floor else {}),
    }
    request = {
        "remote": repository_remote_url(root) or "local",
        "commit": candidate_head,
        "tree": candidate_tree,
        "action": "control-replacement",
        "proof_floor_id": "ethos:control-replacement:v1",
        "proof_floor_digest": canonical_json_digest(subject),
        "policy_digest": proof.policy_digest,
        "implementation_digest": "",
    }
    return subject, request, []


def _verification_report(
    *,
    root: Path,
    accepted_head: str,
    candidate_head: str,
    request: dict[str, object],
    receipt_path: Path | None,
) -> dict[str, object]:
    try:
        prior = independent_verification_policy(root, "control_replacement", tree_ref=accepted_head)
    except ValueError as error:
        if str(error) != INVALID_PROFILE_ERROR:
            raise
        prior = historical_verification_policy(root, "control_replacement", tree_ref=accepted_head)
    proposed = independent_verification_policy(root, "control_replacement", tree_ref=candidate_head)
    modes = {"disabled": 0, "optional": 1, "required": 2}
    policy = max((prior, proposed), key=lambda item: modes[item.mode])
    return configured_verification_report(
        root=root,
        policy=policy,
        request=request,
        receipt_path=receipt_path,
    )


def _control_digest(root: Path, head: str, paths: tuple[str, ...]) -> str | None:
    """Return the content-addressed control snapshot for one immutable Git tree."""
    records = []
    for path in paths:
        probe = git.run_git(
            root,
            "ls-tree",
            "-z",
            head,
            "--",
            path,
            check=False,
            text=False,
        )
        if probe.returncode != 0:
            return None
        content = (
            git.run_git(
                root,
                "show",
                f"{head}:{path}",
                check=False,
                text=False,
            )
            if probe.stdout
            else None
        )
        if content is not None and content.returncode != 0:
            return None
        records.append(
            {
                "path": path,
                "present": bool(probe.stdout),
                "tree_entry_sha256": hashlib.sha256(probe.stdout).hexdigest(),
                "sha256": hashlib.sha256(content.stdout).hexdigest() if content else "",
            }
        )
    return canonical_json_digest(records)
