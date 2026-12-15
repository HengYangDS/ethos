"""The console's resolved-root scope."""

from typing import TYPE_CHECKING

import pytest

from ethos.application.console import resolve_root
from ethos.application.console import resolved_root
from ethos.application.console import resolved_root_bound

if TYPE_CHECKING:
    from pathlib import Path


def test_the_resolved_root_scope_clears_and_restores_its_context(tmp_path: Path) -> None:
    """The block owns the root: `None` inside, the caller's value back after, even on a raise.

    The outer scope restores what the test found, so an in-process run here leaves no root for
    the next one; the inner ones show both exits.
    """
    with resolved_root_bound():
        resolve_root(tmp_path)
        assert resolved_root() == tmp_path.resolve()

        with resolved_root_bound():
            assert resolved_root() is None
        assert resolved_root() == tmp_path.resolve()

        def failing() -> None:
            message = "the block fails"
            with resolved_root_bound():
                assert resolved_root() is None
                raise RuntimeError(message)

        with pytest.raises(RuntimeError):
            failing()
        assert resolved_root() == tmp_path.resolve()
