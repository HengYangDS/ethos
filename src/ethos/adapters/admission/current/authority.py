"""Resolve current Work Lane authoring authority from the minimal Lease relation."""

import shlex
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ethos.adapters.actor import ACTOR_STEP
from ethos.adapters.actor import TAKEOVER_STEP
from ethos.adapters.actor import handoff_step
from ethos.adapters.actor import rebind_step
from ethos.adapters.holder_identity import holder_gaps
from ethos.adapters.repo.git import current_tree
from ethos.adapters.repo.git import git_stdout
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.normalization.coercion import integer_value

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.contracts.verdict import Verdict


@dataclass(frozen=True, slots=True)
class CurrentAuthority:
    """One actor-to-lane Lease decision plus fresh Git observations."""

    verdict: Verdict
    reason: str
    branch: str
    actor: str
    lease: dict[str, object]
    current_head: str
    current_tree: str
    binding_head: str = ""
    head_source: str = "head"
    required: bool = True

    def recovery(self, root: Path) -> tuple[str, bool]:
        """Return the sole public recovery command and decision boundary."""
        if self.reason.startswith("work_lane_missing_lease:") and self.actor:
            return shlex.join(
                (
                    "ethos",
                    "lane",
                    "lease",
                    "reacquire",
                    "--path",
                    str(root.resolve()),
                    "--holder-ref",
                    self.actor,
                    "--root",
                    str(root.resolve()),
                    "--json",
                )
            ), True
        if self.reason.startswith("invocation_actor_missing:"):
            return ACTOR_STEP, False
        if self.reason.startswith("lease_binding_missing:") and (
            rebind := rebind_step(root, self.branch, self.lease)
        ):
            return rebind, True
        # The caller's label is the holder's, but another session holds the lane: no handoff to
        # the caller can make it the holder, so the step names who decides.
        if self.reason.startswith("lease_binding_mismatch:"):
            return TAKEOVER_STEP, True
        # A Lease whose coordinates cannot be read names no handoff; the step is the lane's status.
        if self.reason.startswith("lease_holder_mismatch:") and (
            handoff := handoff_step(root, self.branch, self.lease, self.actor)
        ):
            return handoff, True
        return f"ethos lane status --root {root.resolve().as_posix()} --json", False

    def projection(self) -> dict[str, object]:
        """Project the same minimal authority for readers, guards, and hooks."""
        return {
            "verdict": self.verdict,
            "required": self.required,
            "branch": self.branch,
            "holder_ref": str(self.lease.get("holder_ref") or ""),
            "invocation_holder_ref": self.actor,
            "generation": integer_value(self.lease.get("generation")),
            "expires_at": str(self.lease.get("expires_at") or ""),
            "current_head": self.current_head,
            "current_tree": self.current_tree,
            "binding_head": self.binding_head or self.current_head,
            "head_source": self.head_source,
            "reason": self.reason,
            "required_gaps": [] if self.verdict == "pass" else [self.reason],
        }


def resolve_current_authority(
    *,
    root: Path,
    branch: str,
    lease: dict[str, object],
    actor: str,
    current_head: str,
    binding_head: str = "",
    head_source: str = "head",
    required: bool = True,
    **_retired: object,
) -> CurrentAuthority:
    """Resolve authoring solely from role, holder equality, generation, and expiry."""
    authoritative_head = binding_head or current_head
    observed_tree = current_tree(root, authoritative_head) if authoritative_head else ""
    if not required:
        return CurrentAuthority(
            verdict="pass",
            reason="not_required",
            branch=branch,
            actor=actor,
            lease=lease,
            current_head=current_head,
            current_tree=observed_tree,
            binding_head=authoritative_head,
            head_source=head_source,
            required=False,
        )
    lease_state = str(lease.get("lease_state") or "missing")
    reason = _authority_gap(branch, lease, lease_state, actor)
    verdict: Verdict = "unknown" if lease_state == "unknown" else "block" if reason else "pass"
    return CurrentAuthority(
        verdict,
        reason or "matched",
        branch,
        actor,
        lease,
        current_head,
        observed_tree,
        authoritative_head,
        head_source,
    )


def _authority_gap(branch: str, lease: dict[str, object], lease_state: str, actor: str) -> str:
    """Return the first gap between the caller and the lane's Lease; empty when it holds it."""
    if lease_state == "unknown":
        return f"work_lane_lease_unknown:{branch}"
    if lease_state == "expired":
        return f"work_lane_lease_expired:{branch}"
    if lease_state != "valid" or not lease.get("holder_ref"):
        return f"work_lane_missing_lease:{branch}"
    if not actor:
        return f"invocation_actor_missing:{branch}"
    if identity_gaps := holder_gaps(lease, branch=branch, actor=actor):
        return identity_gaps[0]
    generation = integer_value(lease.get("generation"))
    return f"lease_generation_missing:{branch}" if generation < 1 else ""


def observe_current_authority(
    *, root: Path, branch: str, actor: str, required: bool, head_source: str = "head"
) -> CurrentAuthority:
    """Read the minimal Lease and fresh Git coordinates once."""
    lease = leases_by_branch(root).get(branch, {}) if required else {}
    head = git_stdout(root, "rev-parse", "HEAD")
    binding = (
        git_stdout(root, "rev-parse", "--verify", f"refs/heads/{branch}")
        if head_source == "rebase_branch_ref"
        else head
    )
    return resolve_current_authority(
        root=root,
        branch=branch,
        lease=lease,
        actor=actor,
        current_head=head,
        binding_head=binding,
        head_source=head_source,
        required=required,
    )
