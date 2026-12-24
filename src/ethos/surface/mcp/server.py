"""Project native application operations through a root-bound MCP transport."""

import math
from collections.abc import Callable
from functools import partial
from functools import wraps
from pathlib import Path
from typing import Any
from typing import override

import anyio
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.server.middleware import CallNext
from fastmcp.server.middleware import Middleware
from fastmcp.server.middleware import MiddlewareContext
from fastmcp.tools import FunctionTool
from fastmcp.tools import ToolResult
from mcp.types import CallToolRequestParams
from mcp.types import ToolAnnotations

from ethos.application.adoption import adopt_repository
from ethos.application.caller import IDENTITY_CHANGED
from ethos.application.caller import IDENTITY_UNREADABLE
from ethos.application.caller import BoundCaller
from ethos.application.inspection import inspect_repository
from ethos.application.land.operation import land_repository
from ethos.application.plan import plan_repository
from ethos.application.publication.operation import publish_repository
from ethos.application.result_projection import with_repairs
from ethos.application.result_projection import with_runtime
from ethos.repository.paradigm.parameters import seconds
from ethos.result import EthosResult

# What this transport says for each cause a bound caller can stop presenting. Only a changed
# identity is repaired by a restart; an anchor the process table cannot be read for is not.
_IDENTITY_REFUSALS = {
    IDENTITY_CHANGED: "MCP process identity changed; restart with the intended actor.",
    IDENTITY_UNREADABLE: (
        "MCP process identity unreadable: the process table cannot be read, so this server "
        "cannot verify its session anchor, and a restart does not change that."
    ),
}


class _BoundCalls(Middleware):
    """Keep process identity stable and drain each call before its successor."""

    def __init__(
        self, timeout_seconds: float, *, target_binding: tuple[Path, Path] | None = None
    ) -> None:
        self.timeout_seconds = timeout_seconds
        self.caller = BoundCaller.observe()
        self.target_binding = target_binding
        self.lock = anyio.Lock()

    @override
    async def on_call_tool(
        self,
        context: MiddlewareContext[CallToolRequestParams],
        call_next: CallNext[CallToolRequestParams, ToolResult],
    ) -> ToolResult:
        try:
            with anyio.fail_after(self.timeout_seconds):
                async with self.lock:
                    # One process-table entry is read off the event loop, so the call's own
                    # deadline still ends a read that does not return.
                    mismatch = await anyio.to_thread.run_sync(
                        self.caller.mismatch, abandon_on_cancel=True
                    )
                    if mismatch:
                        raise ToolError(_IDENTITY_REFUSALS[mismatch])
                    if self.target_binding is not None:
                        requested, physical = self.target_binding
                        try:
                            current = requested.resolve(strict=False)
                        except (OSError, RuntimeError) as error:
                            message = (
                                "MCP target binding unavailable; restart with the intended root."
                            )
                            raise ToolError(message) from error
                        if current != physical:
                            message = "MCP target binding changed; restart with the intended root."
                            raise ToolError(message)
                    result = await call_next(context)
                    await anyio.lowlevel.checkpoint()
        except TimeoutError:
            message = "Request deadline exceeded; outcome not acknowledged; observe before retry."
            raise ToolError(message) from None
        else:
            return result


def _naming_runtime(operation: Callable[..., EthosResult]) -> Callable[..., EthosResult]:
    """Return the operation's result with its build and its gaps' repairs, as the CLI does."""

    @wraps(operation)
    def named(*args: Any, **kwargs: Any) -> EthosResult:
        return with_runtime(with_repairs(operation(*args, **kwargs)))

    return named


def create_server(
    root: Path, *, create_target: bool = False, timeout_seconds: float | None = None
) -> FastMCP:
    """Bind one repository or an explicit absent formation target without effects."""
    timeout_seconds = seconds("request", timeout_seconds)
    if not 0 < timeout_seconds < math.inf:
        message = "MCP timeout must be finite and positive."
        raise ValueError(message)
    if create_target:
        requested = root.absolute()
        try:
            parent = requested.parent.resolve(strict=True)
        except (OSError, RuntimeError) as error:
            message = "formation_parent_unsafe"
            raise ValueError(message) from error
        if not parent.is_dir():
            message = "formation_parent_unsafe"
            raise ValueError(message)
        physical = parent / requested.name
        if (
            requested.exists()
            or requested.is_symlink()
            or physical.exists()
            or physical.is_symlink()
        ):
            message = "formation_target_exists"
            raise ValueError(message)
        target = requested
        target_binding = (requested, physical)
    else:
        try:
            target = root.resolve(strict=True)
        except (OSError, RuntimeError) as error:
            message = "mcp_root_unavailable"
            raise ValueError(message) from error
        target_binding = None
    first_action = (
        "Preview adopt with create=true before status; after formation, read status and follow "
        "its current continuation. "
        if create_target
        else "Read status and follow its current continuation. "
    )
    server = FastMCP(
        "ETHOS",
        instructions=(
            "This instance is bound to one repository and its startup process actor. "
            f"{first_action}Adoption preview is not "
            "authorization. Review exact inputs before requesting an effect. "
            "Deadlines include queueing; synchronous work drains before completion. "
            "Cancellation or connection loss does not prove rollback: observe before retry."
        ),
        strict_input_validation=True,
        tasks=False,
        mask_error_details=True,
        middleware=[_BoundCalls(timeout_seconds, target_binding=target_binding)],
    )
    for name, operation in (
        ("status", inspect_repository),
        ("plan", plan_repository),
        ("adopt", adopt_repository),
        ("land", land_repository),
        ("publish", publish_repository),
    ):
        server.add_tool(
            FunctionTool.from_function(
                partial(_naming_runtime(operation), target),
                name=name,
                description=operation.__doc__,
                run_in_thread=True,
                annotations=ToolAnnotations(
                    read_only_hint=name in {"status", "plan"}, open_world_hint=False
                ),
            )
        )
    return server
