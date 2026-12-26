"""Continuation and recovery checks for absorbed-ref retirement."""

import shlex
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def continuation(
    repo: Path,
    *,
    branch: str,
    expect_head: str,
    accepted_head: str,
    authorize: bool,
    confirm_irreversible: bool,
    apply: bool,
    required_gaps: list[str],
) -> dict[str, object]:
    if required_gaps:
        decision_required = any(
            gap in {"authorization_required", "irreversible_confirmation_required"}
            for gap in required_gaps
        )
        if set(required_gaps).issubset(
            {"authorization_required", "irreversible_confirmation_required"}
        ):
            action = apply_command(repo, branch, expect_head, accepted_head)
        elif "legacy_role_ref_protected" in required_gaps:
            action = (
                f"ethos land --closeout --expect-head {accepted_head} "
                f"--root {shlex.quote(repo.as_posix())} --json"
            )
        else:
            action = f"ethos lane status --root {shlex.quote(repo.as_posix())} --json"
        return {"next_action": action, "user_decision_required": decision_required}
    if not apply or not authorize or not confirm_irreversible:
        return {
            "next_action": apply_command(repo, branch, expect_head, accepted_head),
            "user_decision_required": True,
        }
    return {
        "next_action": f"ethos status --root {shlex.quote(repo.as_posix())} --json",
        "user_decision_required": False,
    }


def apply_command(repo: Path, branch: str, expect_head: str, accepted_head: str) -> str:
    return (
        "ethos lane retire absorbed-ref "
        f"--branch {shlex.quote(branch)} --expect-head {expect_head} "
        f"--accepted-head {accepted_head} --authorize --confirm-irreversible --apply "
        f"--root {shlex.quote(repo.as_posix())} --json"
    )


def require_recovery_plan(digest: str, intent: dict[str, object]) -> None:
    if digest != intent.get("plan_digest"):
        message = "git_effect_recovery_unproven"
        raise ValueError(message)
