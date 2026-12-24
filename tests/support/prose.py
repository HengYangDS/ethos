"""Run the shipped Vale policy over authored sources."""

import json
from typing import TYPE_CHECKING

from ethos.adapters.process import run_command
from ethos.adapters.repo.runtime.materialization.native_supply import resolve_native_tool
from ethos.repository.release.resources import canonical_resource

if TYPE_CHECKING:
    from pathlib import Path


def _policy() -> str:
    """Return the shipped Vale policy's path, which every prose test needs here."""
    config = canonical_resource(".config/checks/vale/vale.ini")
    assert config.is_file(), "The common native Vale policy must ship with ETHOS."
    return str(config)


def vale(root: Path, *sources: Path) -> tuple[int, dict[str, list[dict[str, object]]]]:
    """Return Vale's exit code and its rows by path, the sources unchanged and stderr empty."""
    original = [source.read_bytes() for source in sources]
    result = run_command(
        root,
        (
            str(resolve_native_tool("vale")),
            "--no-global",
            f"--config={_policy()}",
            "--output=JSON",
            "--no-color",
            *map(str, sources),
        ),
        timeout=20,
    )
    assert not result.stderr
    assert [source.read_bytes() for source in sources] == original
    return result.returncode, json.loads(result.stdout)
