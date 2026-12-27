"""Build every catalog command from its declaration, and run the operation a request selects.

A command's parameters are its request's fields, positionals first, spelled as the catalog spells
them with no negated forms, then `--root`, `--actor` and `--json`; a command that exits as its
child does keeps `--actor` among the child's words. Running one selects its operation through the
shared selection, binds the root that operation needs and the actor that runs it, reads standard
input when the request asks for it, and exits as it declares; `--help --json` prints the same
declarations as data. Only the commands under the invoked word are built.
"""

import inspect
import sys
from collections.abc import Callable
from collections.abc import Mapping
from collections.abc import Sequence
from importlib import import_module
from pathlib import Path
from typing import Annotated
from typing import Any
from typing import cast
from typing import get_origin

from cyclopts import App
from cyclopts import Parameter

from ethos.application.catalog import Refused
from ethos.application.catalog import Selected
from ethos.application.catalog import invoke
from ethos.application.catalog import select_operation
from ethos.application.catalog import usage_refusal
from ethos.application.console import resolve_root
from ethos.application.invocation import ACTOR_INPUT
from ethos.contracts.operations.catalog import COMMANDS
from ethos.contracts.operations.catalog import GROUPS
from ethos.contracts.operations.catalog import command_path
from ethos.contracts.operations.catalog import takes_actor
from ethos.contracts.operations.declaration import Command
from ethos.contracts.operations.declaration import CommandRequest
from ethos.contracts.operations.declaration import Group
from ethos.contracts.operations.declaration import exits
from ethos.result import EthosResult
from ethos.surface.cli.application import app
from ethos.surface.cli.output import JsonFlag
from ethos.surface.cli.output import emit
from ethos.surface.cli.root_binding import RootOption

_KEYWORD = inspect.Parameter.KEYWORD_ONLY
_ACTOR = Annotated[str, Parameter(name=ACTOR_INPUT.flag, help=ACTOR_INPUT.description)]
# The options every command takes besides its request: the bound root, the executor's own
# identity and the JSON frame.
_OPTIONS = (
    inspect.Parameter("root", _KEYWORD, default=None, annotation=RootOption | None),
    inspect.Parameter(ACTOR_INPUT.name, _KEYWORD, default=None, annotation=_ACTOR | None),
    inspect.Parameter("json_output", _KEYWORD, default=False, annotation=JsonFlag),
)


def _help(command: Command) -> str:
    """Render one command's help: its summary and each operation with the flags that select it."""
    lines = [command.summary, "", "Each operation runs when exactly its flags are given:", ""]
    for item in command.operations:
        flags = [command.flag(name) for name, want in item.selectors if want in {"true", "set"}]
        selected = f" (`{' '.join(flags)}`)" if flags else ""
        lines.append(f"- `{item.id}`{selected}: {item.summary}")
    return "\n".join(lines)


def _flags(command: Command) -> Parameter:
    """Spell one command's fields as the catalog declares them, with no negated forms."""
    return Parameter(negative=(), name_transform=lambda field: command.flag(field)[2:])


def _parameter(command: Command, name: str) -> inspect.Parameter:
    """Return one request field as the parameter Cyclopts reads, with its help text."""
    info = command.request.model_fields[name]
    # The field's type, known only at run time, as the annotation Cyclopts converts a value to.
    annotation: Any = info.annotation
    return inspect.Parameter(
        name,
        inspect.Parameter.POSITIONAL_OR_KEYWORD if name in command.positionals else _KEYWORD,
        default=inspect.Parameter.empty if info.is_required() else info.default,
        annotation=Annotated[
            annotation,
            Parameter(
                help=info.description or "",
                allow_leading_hyphen=name in command.hyphen,
                consume_multiple=get_origin(annotation) is tuple,
            ),
        ],
    )


def _signature(command: Command) -> inspect.Signature:
    """Return the parameters Cyclopts reads: positional fields, keyword-only fields, the options."""
    fields = [name for name in command.request.model_fields if name not in command.positionals]
    named = [_parameter(command, name) for name in (*command.positionals, *fields)]
    # A command that hands its words to a child takes no actor option, so the child keeps its own.
    passes = not takes_actor(command)
    options = [item for item in _OPTIONS if not (passes and item.name == ACTOR_INPUT.name)]
    return inspect.Signature([*named, *options])


def _standard_input(command: Command, chosen: Selected) -> str:
    """Read standard input when the request's `-` value or flag asks for it."""
    asked = bool(command.stdin) and getattr(chosen.request, command.stdin) in {"-", True}
    return sys.stdin.read(command.stdin_limit or -1) if asked else ""


def run(
    name: str,
    request: Mapping[str, object] | CommandRequest,
    root: Path | None,
    *,
    json_output: bool,
    actor: str | None = None,
) -> None:
    """Run the operation one request selects as the given actor, or report why it selects none."""
    chosen = select_operation(name, request)
    if isinstance(chosen, Refused):
        emit(chosen.result, json_output=json_output)
        return
    operation = chosen.operation
    if operation.creates_root and root is None:
        refusal = usage_refusal(name, ("formation_root_required",), {"operation": operation.id})
        emit(refusal, json_output=json_output)
        return
    target = root if operation.creates_root and root is not None else resolve_root(root)
    stdin = _standard_input(COMMANDS[name], chosen)
    result = invoke(name, target, chosen.request, stdin=stdin, actor=actor)
    status = result.data.get("exit_status") if operation.exit == "process" else None
    if isinstance(status, int):
        raise SystemExit(status)
    emit(
        result,
        json_output=json_output,
        enforce=operation.exit != "observe",
        artifact_root=None if operation.creates_root else target,
    )


def _function(command: Command) -> Callable[..., None]:
    """Return the function Cyclopts calls for one command, with the signature it reads."""
    signature = _signature(command)

    def call(*args: object, **kwargs: object) -> None:
        fields = signature.bind(*args, **kwargs).arguments
        root = cast("Path | None", fields.pop("root", None))
        actor = cast("str | None", fields.pop(ACTOR_INPUT.name, None))
        json_output = bool(fields.pop("json_output", False))
        run(command.name, fields, root, json_output=json_output, actor=actor)

    vars(call)["__signature__"] = signature
    return call


def _group(words: Sequence[str]) -> App:
    """Return the Cyclopts application of one path prefix, declaring each missing level."""
    parent = app
    for depth, word in enumerate(words, start=1):
        if word not in parent:
            group = GROUPS[" ".join(words[:depth])]
            parent.command(App(name=word, help=group.help, show=not group.hidden))
        parent = parent[word]
    return parent


def register(word: str = "") -> None:
    """Declare the catalog commands whose path starts with one word, or every one for none.

    The MCP launcher, the one command outside the catalog, declares itself as its module loads, so
    it is loaded for its own word or for none.
    """
    if word in {"", "mcp"}:
        import_module("ethos.surface.cli.root.mcp")
    for name, command in COMMANDS.items():
        *prefix, leaf = name.split()
        if word in {"", name.split()[0]} and leaf not in (group := _group(prefix)):
            group.command(
                _function(command),
                name=leaf,
                help=_help(command),
                default_parameter=_flags(command),
            )


def _entries(prefix: str) -> tuple[list[Command], list[Group]]:
    """Return the commands and the shown groups one word below a prefix, the root's for none."""
    commands = [item for item in COMMANDS.values() if item.name.rpartition(" ")[0] == prefix]
    groups = [item for item in GROUPS.values() if item.name.rpartition(" ")[0] == prefix]
    return commands, [group for group in groups if not group.hidden]


def help_result(words: Sequence[str]) -> EthosResult | None:
    """Return the part of the catalog that the words name: one command, or a group's own entries.

    A group, or the root for no words, lists each command one word below it in full and each shown
    group one word below it by its name and help, so that a group whose commands lie in nested
    groups stays within the help budget. None means the words name neither.
    """
    named, prefix = command_path(words), " ".join(words)
    if named is None and words and prefix not in GROUPS:
        return None
    commands, groups = ([named], []) if named else _entries(prefix)
    return EthosResult(
        command="help",
        verdict="pass",
        state="described",
        summary={"operation_count": sum(len(item.operations) for item in commands)},
        data={
            "commands": [
                {
                    "name": command.name,
                    "summary": command.summary,
                    "flags": {field: command.flag(field) for field in command.request.model_fields},
                    "request_schema": command.request.model_json_schema(),
                    "operations": [
                        {
                            "id": item.id,
                            "summary": item.summary,
                            "selectors": dict(item.selectors),
                            "request": sorted(item.request),
                            "effects": list(item.effects),
                            "destructive": item.destructive,
                            "authorization": item.authorization,
                            "exit": item.exit,
                            "creates_root": item.creates_root,
                        }
                        for item in command.operations
                    ],
                }
                for command in commands
            ],
            "groups": [{"name": group.name, "help": group.help} for group in groups],
            "exits": [row.to_contract() for row in exits()],
        },
    )
