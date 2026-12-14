"""Resolve current Work Lane authoring authority from the minimal Lease relation."""

import shlex
import sqlite3
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ethos.adapters.actor import ACTOR_STEP
from ethos.adapters.actor import process_actor
from ethos.adapters.holder_identity import holder_gaps
from ethos.adapters.holder_identity import identity_gaps_of
from ethos.adapters.holder_identity import identity_lane
from ethos.adapters.holder_identity import identity_step
from ethos.adapters.mutation.remediation.schema_repair import schema_repair_command
from ethos.adapters.repo.git import current_tree
from ethos.adapters.repo.git import git_stdout
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.contracts.outcome import refused_gaps
from ethos.normalization.coercion import integer_value

if TYPE_CHECKING:
    from collections.abc import Sequence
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
    # Every identity gap the Lease check found, the reason first; a refusal carries them all.
    identity_gaps: tuple[str, ...] = ()

    @property
    def gaps(self) -> tuple[str, ...]:
        """Return every gap of a refusal: all its identity gaps, else its one reason."""
        return () if self.verdict == "pass" else self.identity_gaps or (self.reason,)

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
        # A store that cannot be read or a schema that refuses is repaired by the hook, not by a
        # second read of the same store.
        if self.reason == "state_store_unreadable" or self.reason.startswith("state_schema_"):
            return schema_repair_command(root, self.gaps), True
        # A Lease whose coordinates cannot be read names no step; the step is the lane's status.
        if step := identity_step(
            self.identity_gaps, root=root, branch=self.branch, lease=self.lease, actor=self.actor
        ):
            return step, True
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
            "required_gaps": list(self.gaps),
        }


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
    gaps = _authority_gaps(branch, lease, lease_state, actor)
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
        identity_gaps=identity_gaps_of(gaps),
    )


def _authority_gaps(
    branch: str, lease: dict[str, object], lease_state: str, actor: str
) -> tuple[str, ...]:
    """Return every gap between the caller and the lane's Lease; none when it holds it."""
    if lease_state == "unknown":
        return (f"work_lane_lease_unknown:{branch}",)
    if lease_state == "expired":
        return (f"work_lane_lease_expired:{branch}",)
    if lease_state != "valid" or not lease.get("holder_ref"):
        return (f"work_lane_missing_lease:{branch}",)
    if not actor:
        return (f"invocation_actor_missing:{branch}",)
    generation = integer_value(lease.get("generation"))
    missing = (f"lease_generation_missing:{branch}",) if generation < 1 else ()
    return (*holder_gaps(lease, branch=branch, actor=actor), *missing)


def observe_current_authority(
    *, root: Path, branch: str, actor: str, required: bool, head_source: str = "head"
) -> CurrentAuthority:
    """Read the minimal Lease and fresh Git coordinates once.

    A state store that cannot be read names one registered code: the store's own message names
    no code, and it is raised inside a reader that every write path shares.
    """
    try:
        lease = leases_by_branch(root).get(branch, {}) if required else {}
    except OSError, sqlite3.Error:
        return CurrentAuthority(
            "block",
            "state_store_unreadable",
            branch,
            actor,
            {},
            "",
            "",
            head_source=head_source,
            required=required,
        )
    except (RuntimeError, ValueError) as error:
        # A schema refusal carries its own registered codes and its own repair; anything else is
        # named as a store that cannot be read, never by its own message.
        gaps = refused_gaps(error)
        named = gaps if gaps and gaps[0].partition(":")[0].startswith("state_schema_") else ()
        return CurrentAuthority(
            "block",
            named[0] if named else "state_store_unreadable",
            branch,
            actor,
            {},
            "",
            "",
            head_source=head_source,
            required=required,
            identity_gaps=named,
        )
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
