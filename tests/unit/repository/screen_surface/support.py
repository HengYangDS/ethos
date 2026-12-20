"""Shared fixtures of the screen surface tests: the scan and its gap keys."""

from typing import TYPE_CHECKING

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.screen_output import screen_output_gaps
from tests.support.governed_repository import write_test_profile
from tests.support.governed_repository import write_tree

if TYPE_CHECKING:
    from pathlib import Path

PROFILE = ".ethos/profile.toml"
SCREEN = "repository_paradigm_screen_output"
LOG = "repository_paradigm_structured_logging"


def screen_gaps(
    root: Path,
    files: dict[str, str],
    *,
    modules: tuple[str, ...] = (),
    received: frozenset[str] = frozenset(),
) -> dict[str, str]:
    """Write the files and optional profile, then return the gap key and repair per gap."""
    write_tree(root, files)
    tracked = frozenset(files)
    if modules:
        write_test_profile(root, screen={"modules": list(modules)})
        tracked |= {PROFILE}
    paradigm = load_repository_paradigm()
    gaps = screen_output_gaps(paradigm, root, tracked - received, tracked)
    return {gap.required_gap: gap.repair for gap in gaps}
