"""Resolve current Work Lane authoring authority from the minimal Lease relation."""

import shlex
import sqlite3
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ethos.adapters.actor import ACTOR_STEP
from ethos.adapters.actor import process_actor
from ethos.adapters.holder_identity import holder_gaps
from ethos.adapters.holder_identity import holder_identity
from ethos.adapters.holder_identity import identity_basis_of
from ethos.adapters.holder_identity import identity_gaps_of
from ethos.adapters.holder_identity import identity_lane
from ethos.adapters.holder_identity import identity_step
from ethos.adapters.repo.git import current_tree
from ethos.adapters.repo.git import git_stdout
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.normalization.coercion import integer_value

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ethos.adapters.holder_identity import HolderIdentity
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
    # Every gap the Lease check found, the reason first; a refusal carries them all.
    all_gaps: tuple[str, ...] = ()
    # The caller's identity, observed once where the gaps were decided; None when none was read.
    identity: HolderIdentity | None = None

    @property
    def identity_basis(self) -> str:
        """Return how the caller's identity was known, from the reading that decided the gaps."""
        return "" if self.identity is None else identity_basis_of(self.identity)

    @property
    def identity_gaps(self) -> tuple[str, ...]:
        """Return the gaps holder identity answers, derived so the two cannot disagree."""
        return identity_gaps_of(self.all_gaps)

    @property
    def gaps(self) -> tuple[str, ...]:
        """Return every gap of a refusal: all of them, else its one reason."""
        return () if self.verdict == "pass" else self.all_gaps or (self.reason,)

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
        # A Lease whose coordinates cannot be read names no step; the step is the lane's status.
        if step := identity_step(
            self.identity_gaps,
            root=root,
            branch=self.branch,
            lease=self.lease,
            actor=self.actor,
            identity=self.identity,
        ):
            return step, True
        return lane_status_command(root), False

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
            "required_gaps": list(self.gaps),
        }


def lane_status_command(root: Path) -> str:
    """Return the lane status read that a refusal without a named step continues to."""
    return shlex.join(("ethos", "lane", "status", "--root", root.resolve().as_posix(), "--json"))


def identity_recovery(root: Path, gaps: Sequence[str]) -> str:
    """Return the step for a refusal's identity gaps, read from the Lease of the lane they name.

    A surface that has no current authority of its own, such as a landing, passes its gaps here
    so that it names the same step as every other lane write. It runs where a refusal is already
    decided, often inside the handler of a failed read, so a state store that cannot be read names
    no step and the surface keeps its own.
    """
    identity = identity_gaps_of(gaps)
    # A contradicting ref names a holder ref, not a lane, so the lane comes from a gap that has one.
    branch = identity_lane(identity)
    if not branch:
        return ""
    try:
        lease = leases_by_branch(root).get(branch, {})
    except OSError, RuntimeError, sqlite3.Error, ValueError:
        return ""
    return identity_step(identity, root=root, branch=branch, lease=lease, actor=process_actor())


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
    gaps, identity = _authority_gaps(branch, lease, lease_state, actor)
    reason = gaps[0] if gaps else ""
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
        all_gaps=gaps,
        identity=identity,
    )


def _authority_gaps(
    branch: str, lease: dict[str, object], lease_state: str, actor: str
) -> tuple[tuple[str, ...], HolderIdentity | None]:
    """Return every gap between the caller and the lane's Lease, and the identity it observed.

    The identity is observed once, here, and the same observation decides the gap, the basis a
    surface reports and the recovery step; a second read could see a different process table and
    tell two stories.
    """
    if lease_state == "unknown":
        return (f"work_lane_lease_unknown:{branch}",), None
    if lease_state == "expired":
        return (f"work_lane_lease_expired:{branch}",), None
    if lease_state != "valid" or not lease.get("holder_ref"):
        return (f"work_lane_missing_lease:{branch}",), None
    if not actor:
        return (f"invocation_actor_missing:{branch}",), None
    observed = holder_identity()
    generation = integer_value(lease.get("generation"))
    missing = (f"lease_generation_missing:{branch}",) if generation < 1 else ()
    gaps = holder_gaps(lease, branch=branch, actor=actor, identity=observed)
    return (*gaps, *missing), observed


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
