"""The identity a long-lived transport binds at start and must still present on every call.

A transport such as the MCP server starts once and then acts for many calls. It binds the declared
actor and the derived holder identity of its own lineage when it starts; each call checks both
again, so neither a changed `ETHOS_ACTOR` nor a restarted session anchor is re-admitted.
"""

from dataclasses import dataclass

from ethos.adapters.actor import process_actor
from ethos.adapters.holder_identity import HolderIdentity
from ethos.adapters.holder_identity import holder_identity
from ethos.adapters.holder_identity import identity_holds


@dataclass(frozen=True, slots=True)
class BoundCaller:
    """The declared actor and derived identity a transport observed when it started."""

    actor: str
    identity: HolderIdentity

    @classmethod
    def observe(cls) -> BoundCaller:
        """Bind the current process's declared actor and its derived lineage."""
        return cls(actor=process_actor(), identity=holder_identity())

    def holds(self) -> bool:
        """Return whether the process still presents the actor and anchor it started with.

        Both reads are cheap: the declared actor and one anchor process entry.
        """
        return process_actor() == self.actor and identity_holds(self.identity)
