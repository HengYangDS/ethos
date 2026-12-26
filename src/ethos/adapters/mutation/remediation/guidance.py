"""Select bounded recovery commands from current lifecycle gaps."""

import shlex
from typing import TYPE_CHECKING

from ethos.adapters.repo.status.bindings import accepted_worktree_root
from ethos.adapters.repo.status.workspace import worktree_records
from ethos.contracts.branch.roles import load_branch_role_policy

if TYPE_CHECKING:
    from pathlib import Path


def proof_recovery_command(expect_head: str, *, change: str = "") -> str:
    """Request the full admission floor; equal default/full floors select the same work."""
    selected = f" --change {shlex.quote(change)}" if change else ""
    return f"ethos prove --full --execute --expect-head {expect_head}{selected} --json"


def archive_change_command(change: str, expect_head: str) -> str:
    """Return the preview of one Change's archive at an exact head."""
    return f"{_archive_change(change, expect_head)} --json"


def archive_recovery_command(
    change: str, expect_head: str, *, subject: str | None = None, compensate: bool = False
) -> str:
    """Return the sole public continuation for an observed archive effect or its compensation."""
    subject_argument = f" --subject {shlex.quote(subject)}" if subject is not None else ""
    mode = " --compensate" if compensate else ""
    return f"{_archive_change(change, expect_head)}{subject_argument}{mode} --apply --json"


def _archive_change(change: str, expect_head: str) -> str:
    return f"ethos lane archive-change --change {change} --expect-head {expect_head}"


def lease_command(verb: str, root: Path) -> str:
    """Return the preview of a Lease's renewal or resumption for one root."""
    return shlex.join(("ethos", "lane", "lease", verb, "--root", root.as_posix()))


def closeout_apply_command(
    root: Path,
    *,
    accepted_head: str,
    candidate_head: str,
    receipt_path: Path | None = None,
    status: dict[str, object] | None = None,
    identity_transition: bool = False,
) -> str:
    """Render the sole exact public accepted-closeout command."""
    worktrees = (
        status.get("worktrees")
        if status is not None
        else worktree_records(root, current_path=root, policy=load_branch_role_policy(root))
    )
    accepted_root = accepted_worktree_root(worktrees, root).resolve()
    receipt = (
        ("--independent-verification-receipt", receipt_path.resolve().as_posix())
        if receipt_path is not None
        else ()
    )
    identity = ("--identity-transition",) if identity_transition else ()
    return shlex.join(
        (
            *("ethos", "land", "--closeout", "--apply", "--authorize"),
            *("--expect-head", accepted_head, "--candidate-head", candidate_head),
            *receipt,
            *identity,
            *("--root", accepted_root.as_posix(), "--json"),
        )
    )


def remediation_data(gaps: tuple[str, ...]) -> dict[str, object]:
    """Carry the remediation hints of a refusal's gaps, as `land` does."""
    hints = remediation_for_gaps(gaps)
    return {"remediation": hints} if hints else {}


def remediation_for_gaps(gaps: tuple[str, ...] | list[str]) -> list[dict[str, object]]:
    """Machine-readable repair hints for common mutation blockers."""
    hints: list[dict[str, object]] = []
    gap_set = tuple(str(gap) for gap in gaps)
    for gap in gap_set:
        if gap in {"work_lane_dirty", "accepted_root_dirty", "candidate_worktree_dirty"}:
            hints.append(
                {
                    "gap": gap,
                    "kind": "dirty_state",
                    "next_action": "inspect dirty_provenance in ethos status --json",
                }
            )
        elif gap == "candidate_base_stale":
            hints.append(
                {
                    "gap": gap,
                    "kind": "stale_base",
                    "next_action": (
                        "ethos lane refresh-base --apply --authorize --expect-head <head> --json"
                    ),
                }
            )
        elif gap == "contradiction":
            hints.append(
                {
                    "gap": gap,
                    "kind": "contradictory_proofs",
                    "next_action": (
                        "this HEAD holds proofs that disagree and another cannot settle them: "
                        "make a new commit, then prove its HEAD"
                    ),
                }
            )
        elif gap == "accepted_advanced_concurrently":
            hints.append(
                {
                    "gap": gap,
                    "kind": "accepted_advanced_concurrently",
                    "next_action": "re-read the accepted head and rebase candidate onto it",
                }
            )
        elif gap.startswith("coordination_gap:scope_overlap:"):
            branch = gap.rsplit(":", 1)[-1]
            hints.append(
                {
                    "gap": gap,
                    "kind": "lane_overlap",
                    "next_action": (
                        f"move the verified head through the legitimate leased lane {branch}"
                    ),
                }
            )
        elif gap.startswith("gate_runtime_missing:"):
            hints.append(
                {
                    "gap": gap,
                    "kind": "repository_runtime_missing",
                    "next_action": (
                        "run the repository's bootstrap verb in the admitted worktree, then retry"
                    ),
                }
            )
        elif gap.startswith("gate_provider_source_mismatch:"):
            gate = gap.split(":", 2)[1]
            hints.append(
                {
                    "gap": gap,
                    "kind": "provider_source_mismatch",
                    "next_action": (
                        f"gate {gate} would run a provider from a build other than the admitted "
                        "head's: read data.required_source_commit, data.running_source_commit and "
                        "data.interpreter, then rerun the proof with the admitted checkout's own "
                        "interpreter"
                    ),
                }
            )
        elif gap.startswith("gate_execution_not_proven:"):
            gate = gap.partition(":")[2]
            hints.append(
                {
                    "gap": gap,
                    "kind": "gate_execution_not_proven",
                    "next_action": (
                        f"gate {gate} did not prove its execution: read the message of check "
                        f"{gate} among the result diagnostics, or its whole stream in the proof "
                        "artifact, repair what it names, then rerun the proof"
                    ),
                }
            )
        elif gap.startswith("gate_timeout:"):
            hints.append(
                {
                    "gap": gap,
                    "kind": "gate_timeout",
                    "next_action": (
                        f"raise the timeout_seconds of gate {gap.partition(':')[2]} within the "
                        "timeout bound, or timeout.gate_seconds with a reason, then rerun the proof"
                    ),
                }
            )
        elif gap.startswith("missing_command:"):
            hints.append(
                {
                    "gap": gap,
                    "kind": "missing_command",
                    "next_action": (
                        f"provide {gap.partition(':')[2]} through the repository's locked supply, "
                        "then rerun the proof"
                    ),
                }
            )
        elif gap.startswith("quality_obligation_unproven:"):
            axis = gap.partition(":")[2]
            hints.append(
                {
                    "gap": gap,
                    "kind": "quality_obligation_unproven",
                    # Only an executed refusal carries `quality_obligation_detail`, and only
                    # when a mapped gate's evidence left subjects unclaimed; a preview or a
                    # focused selection that left the axis out carries none.
                    "next_action": (
                        f"if the result carries data.quality_obligation_detail.{axis}, its "
                        f"unclaimed names the {axis} subjects the gate's evidence did not claim: "
                        "make that evidence measure all of them (for the behavior axis, the "
                        "coverage source its test run declares), then rerun the proof; when the "
                        "detail is absent, fix the axis's declared subjects if the declaration "
                        "is empty or invalid, or rerun the full proof so the mapped gate runs"
                    ),
                }
            )
    return hints
