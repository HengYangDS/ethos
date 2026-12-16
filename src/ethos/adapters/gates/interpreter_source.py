"""Refuse, before a proof waits, the interpreter that its install smoke could not copy."""

import sys
from pathlib import Path

from ethos.adapters.repo.gate_policy import repository_python
from ethos.adapters.repo.runtime.materialization.python_environment import (
    require_python_image_source,
)
from ethos.contracts.outcome import os_error_gap
from ethos.contracts.outcome import refused_gaps


def interpreter_source_report(root: Path) -> dict[str, object]:
    """Judge the checkout's interpreter with the install smoke's own admission rule."""
    python = Path(repository_python(root) or sys.executable)
    try:
        source = require_python_image_source(python)
    except OSError as error:
        # An interpreter that cannot be run is refused like one that cannot be copied.
        gaps = [os_error_gap("hook_runtime_interpreter_source_unavailable", error)]
    except ValueError as error:
        gaps = list(refused_gaps(error))
    else:
        return {
            "verdict": "pass",
            "interpreter": python.as_posix(),
            "image_source": source["executable"],
            "required_gaps": [],
        }
    return {"verdict": "block", "interpreter": python.as_posix(), "required_gaps": gaps}
