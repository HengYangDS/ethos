"""The docs-registry gate's provider: document metadata, and examples against the catalog."""

from itertools import takewhile
from pathlib import Path

from ethos.adapters.repo.content.observation import observed_document_origins
from ethos.adapters.repo.git import git_files
from ethos.adapters.repo.git_attributes import bound_received_paths
from ethos.adapters.repo.git_attributes import is_repository_top
from ethos.contracts.operations.catalog import GROUPS
from ethos.contracts.operations.catalog import command_path
from ethos.repository.registry.docs.health import docs_health_report

# The reference that `system/gates.toml` spells literally, for the tests that name this provider.
DOCS_REGISTRY_PROVIDER = "ethos.application.docs_registry:docs_registry_report"
# The one command outside the catalog, the MCP transport launcher, and the flags Cyclopts answers
# before any command.
_LAUNCHER = "mcp"
_META = frozenset({"--help", "-h", "--version"})


def _unknown_command(tokens: list[str]) -> str:
    """Return the `ethos` path an example names that no command or group declares, or nothing.

    The words before the first option name a catalog command, which takes every later token, the
    MCP launcher or a group; an example without words is known only as a help or version request.
    """
    words = list(takewhile(lambda token: not token.startswith("-"), tokens))
    if not words:
        return "" if set(tokens[:1]) & _META else "ethos"
    named = command_path(words) is not None or words[0] == _LAUNCHER
    return "" if named or " ".join(words) in GROUPS else " ".join(("ethos", *words))


def docs_registry_report(root: Path) -> dict[str, object]:
    """Validate docs metadata, and their command examples against the catalog's paths.

    Below the repository top the report is asked for neither a tracked list nor marks, so the
    ceiling is judged against what `docs_health_report` reads on disk. `None` and `()` are two
    answers and stay two: `None` says the root is not a top, `()` says a top with no tracked page.
    """
    tracked = tuple(git_files(root, "*.md")) if is_repository_top(root) else None
    return docs_health_report(
        root,
        command_validator=_unknown_command,
        tracked_documents=tracked,
        received_paths=bound_received_paths(root, tracked) if tracked is not None else frozenset(),
        retained_origins=observed_document_origins(root),
    )
