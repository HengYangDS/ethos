"""Engine wheels that hold the real observer entries, for observer-wheel derivation tests."""

import io
import zipfile
from pathlib import Path

from ethos.adapters.repo.runtime.materialization.observer_wheel import OBSERVER_ENTRIES

SOURCE = Path(__file__).resolve().parents[2] / "src"


def engine_wheel_bytes(version: str, *, name: str = "ethos") -> bytes:
    """Return an engine-shaped wheel holding the current observer sources and one other module."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as wheel:
        for entry in OBSERVER_ENTRIES:
            wheel.writestr(entry, (SOURCE / entry).read_bytes())
        wheel.writestr("ethos/cli.py", "print('engine')\n")
        info = f"{name}-{version}.dist-info"
        wheel.writestr(
            f"{info}/METADATA",
            f"Metadata-Version: 2.4\nName: {name}\nVersion: {version}\n"
            "Requires-Python: >=3.14,<3.15\n\nThe engine.\n",
        )
    return buffer.getvalue()
