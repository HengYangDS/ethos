"""Refuse, before a proof waits, the interpreter that its install smoke could not copy."""

import sys
from pathlib import Path

from ethos.adapters.repo.gate_policy import repository_python
from ethos.adapters.repo.runtime.materialization.python_environment import (
    require_python_image_source,
)
from ethos.contracts.outcome import refused_gaps


def interpreter_source_report(root: Path) -> dict[str, object]:
    """Judge the checkout's interpreter with the install smoke's own admission rule."""
    python = Path(repository_python(root) or sys.executable)
    try:
        source = require_python_image_source(python)
    except ValueError as error:
        return {
            "verdict": "block",
            "interpreter": python.as_posix(),
            "required_gaps": list(refused_gaps(error)),
        }
    return {
        "verdict": "pass",
        "interpreter": python.as_posix(),
        "image_source": source["executable"],
        "required_gaps": [],
    }
