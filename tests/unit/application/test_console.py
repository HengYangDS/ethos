"""The console's resolved-root state and the scope that brackets it."""

from typing import TYPE_CHECKING

import pytest

from ethos.application import console

if TYPE_CHECKING:
    from pathlib import Path


def test_resolved_root_bound_binds_its_root_and_restores_the_earlier_one(tmp_path: Path) -> None:
    """The block reads its bound root, and every exit restores what the context held on entry."""
    first = tmp_path / "first"
    second = tmp_path / "second"
    first.mkdir()
    second.mkdir()
    entry = console.resolved_root()

    with console.resolved_root_bound(None):
        assert console.resolved_root() is None
        console.resolve_root(first)
        with console.resolved_root_bound(second):
            assert console.resolved_root() == second.resolve()
        assert console.resolved_root() == first.resolve()
        with pytest.raises(RuntimeError):
            _fail_inside_a_bound_block()
        assert console.resolved_root() == first.resolve()

    assert console.resolved_root() == entry


def _fail_inside_a_bound_block() -> None:
    """Raise from inside a bound block, so the block leaves by the exception and restores anyway."""
    message = "a failure inside the block"
    with console.resolved_root_bound(None):
        assert console.resolved_root() is None
        raise RuntimeError(message)
