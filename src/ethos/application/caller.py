"""The identity a long-lived transport binds at start and must still present on every call.

A transport such as the MCP server starts once and then acts for many calls. It binds the declared
actor and the derived holder identity of its own lineage when it starts; each call checks both
again, so neither a changed `ETHOS_ACTOR` nor a restarted session anchor is re-admitted. A process
whose lineage carries no marker binds a declared identity: it has no anchor to read again, and
each call then checks the label alone, the weaker basis admission records for such a caller.
"""

from dataclasses import dataclass

from ethos.adapters.actor import process_actor
from ethos.adapters.holder_identity import ANCHOR_UNREADABLE
from ethos.adapters.holder_identity import HOLDING_ANCHOR_STATES
from ethos.adapters.holder_identity import HolderIdentity
from ethos.adapters.holder_identity import holder_identity
from ethos.adapters.holder_identity import identity_anchor_state

# Why a bound caller no longer holds what it bound. The transport words each cause itself.
IDENTITY_CHANGED = "changed"
IDENTITY_UNREADABLE = "unreadable"


@dataclass(frozen=True, slots=True)
class BoundCaller:
    """The declared actor and derived identity a transport observed when it started."""

    actor: str
    identity: HolderIdentity

    @classmethod
    def observe(cls) -> BoundCaller:
        """Bind the current process's declared actor and its derived lineage."""
        return cls(actor=process_actor(), identity=holder_identity())

    def mismatch(self) -> str:
        """Return why the process no longer presents what it bound, or "" while it does.

        A changed label and a changed anchor are one cause: a restart with the intended actor
        settles both. An anchor the process table cannot be read for is kept apart, because a
        restart changes nothing about the read that failed. A bind whose own read failed is that
        same unreadable state, never the declared basis: `identity_anchor_state` decides, and
        the states that hold are its one owner.
        """
        if process_actor() != self.actor:
            return IDENTITY_CHANGED
        state = identity_anchor_state(self.identity)
        if state in HOLDING_ANCHOR_STATES:
            return ""
        return IDENTITY_UNREADABLE if state == ANCHOR_UNREADABLE else IDENTITY_CHANGED
