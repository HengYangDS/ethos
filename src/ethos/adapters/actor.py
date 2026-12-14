"""The process actor: the one reader of `ETHOS_ACTOR`, its flag and the steps that supply it.

The actor is the executor's own identity. An invocation names it with `--actor`, and `ETHOS_ACTOR`
is the declared fallback. A result that lacks one continues to an instruction that asks for it, and
a result whose actor is not the holder continues to the handoff, never to the holder's name.
"""

import os
import shlex
from typing import TYPE_CHECKING

from ethos.adapters.process import process_input
from ethos.normalization.coercion import integer_value

if TYPE_CHECKING:
    from collections.abc import Mapping
    from contextlib import AbstractContextManager
    from pathlib import Path

ACTOR_VARIABLE = "ETHOS_ACTOR"
ACTOR_FLAG = "--actor"
ACTOR_HELP = "The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback."
# Prose, so the step is an instruction; the invocation names the flag as the step's input.
ACTOR_STEP = f"rerun the command with {ACTOR_FLAG} <your own identity>"
# Prose as well: a takeover needs an accepted authorization, which no preview can supply.
TAKEOVER_STEP = (
    "the lane is bound to another session: its holder hands it off with "
    "`ethos lane handoff transfer`, or an accepted takeover authorization admits "
    "`ethos lane lease takeover`"
)
# Prose as well: a takeover refuses a binding row it cannot read, so the row's owner replaces it.
BINDING_UNREADABLE_STEP = (
    "the lane's stored binding cannot be read by this release: only the session its holder names "
    "can replace it with `ethos lane lease rebind`, and a takeover refuses that row"
)
LOCAL_ISSUER = "agent:local:process:ethos"


def process_actor() -> str:
    """Return the actor this process declares, stripped; empty when it declares none."""
    return os.environ.get(ACTOR_VARIABLE, "").strip()


def process_issuer() -> str:
    """Return the actor that issues this process's records, or the local process default."""
    return process_actor() or LOCAL_ISSUER


def invocation_actor(actor: str | None) -> AbstractContextManager[None]:
    """Let a given actor win over the fallback for one invocation and its children."""
    return process_input(ACTOR_VARIABLE, (actor or "").strip() or None)


def rebind_step(root: Path | None, branch: str, lease: Mapping[str, object]) -> str:
    """Render the preview that records the holder's binding on its unbound Lease generation.

    The preview names the exact authorized apply; a Lease without readable coordinates names
    nothing to rebind and has no step. Without a root the step runs in the lane itself.
    """
    generation = integer_value(lease.get("generation"))
    expires_at = str(lease.get("expires_at") or "").strip()
    holder_ref = str(lease.get("holder_ref") or "").strip()
    if generation < 1 or not (expires_at and holder_ref):
        return ""
    return shlex.join(
        (
            *("ethos", "lane", "lease", "rebind", "--generation", str(generation)),
            *("--expires-at", expires_at, "--branch", branch, "--holder-ref", holder_ref),
            *(() if root is None else ("--root", root.resolve().as_posix())),
            "--json",
        )
    )


def handoff_step(root: Path, branch: str, lease: Mapping[str, object], target: str) -> str:
    """Render the preview that moves one held Lease generation to the target, in the lane.

    A Lease without a readable generation, expiry or holder names nothing to move, and a blank
    target nobody to move it to: neither has a step. The generation is read as every reader
    of a Lease reads it.
    """
    generation = integer_value(lease.get("generation"))
    expires_at = str(lease.get("expires_at") or "").strip()
    holder_ref = str(lease.get("holder_ref") or "").strip()
    if generation < 1 or not (expires_at and holder_ref and target.strip()):
        return ""
    return shlex.join(
        (
            *("ethos", "lane", "handoff", "transfer"),
            *("--generation", str(generation)),
            *("--expires-at", expires_at, "--branch", branch),
            *("--holder-ref", holder_ref, "--target-holder-ref", target),
            *("--root", root.resolve().as_posix(), "--json"),
        )
    )
