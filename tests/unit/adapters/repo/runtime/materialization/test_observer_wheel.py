"""The observer wheel is derived deterministically and installs on an older interpreter."""

import hashlib
import io
import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

from ethos.adapters.repo.runtime.materialization.observer_wheel import OBSERVER_ENTRIES
from ethos.adapters.repo.runtime.materialization.observer_wheel import observer_wheel
from ethos.adapters.repo.runtime.materialization.observer_wheel import observer_wheel_bytes
from tests.support.observer_wheel import engine_wheel_bytes

# An interpreter older than ETHOS's own line, where the host has one.
OLDER = next(
    (path for path in ("/opt/homebrew/bin/python3.12", "/usr/bin/python3") if Path(path).is_file()),
    None,
)


def test_one_engine_wheel_derives_one_observer_wheel_of_its_own_entries() -> None:
    engine = engine_wheel_bytes("0.2.0b14")
    name, first = observer_wheel_bytes(engine)
    assert name == "ethos-0.2.0b14-py3-none-any.whl"
    assert observer_wheel_bytes(engine) == (name, first)
    with zipfile.ZipFile(io.BytesIO(first)) as wheel, zipfile.ZipFile(io.BytesIO(engine)) as source:
        info = "ethos-0.2.0b14.dist-info"
        assert wheel.namelist() == [
            *OBSERVER_ENTRIES,
            f"{info}/METADATA",
            f"{info}/WHEEL",
            f"{info}/RECORD",
        ]
        assert all(wheel.read(entry) == source.read(entry) for entry in OBSERVER_ENTRIES)
        assert {item.compress_type for item in wheel.infolist()} == {zipfile.ZIP_STORED}
        metadata = wheel.read(f"{info}/METADATA").decode()
        assert "Requires-Python: >=3.9\n" in metadata
        assert "Tag: py3-none-any\n" in wheel.read(f"{info}/WHEEL").decode()
        assert wheel.read(f"{info}/RECORD").decode().count("sha256=") == len(OBSERVER_ENTRIES) + 2


@pytest.mark.parametrize("name", ["other", ""])
def test_a_wheel_that_is_not_the_engine_derives_nothing(name: str) -> None:
    engine = engine_wheel_bytes("0.2.0b14", name=name) if name else _without_metadata()
    with pytest.raises(ValueError, match=r"^observer_wheel_source_invalid$"):
        observer_wheel_bytes(engine)


def test_the_stored_observer_wheel_is_named_by_its_digest(tmp_path: Path) -> None:
    engine = tmp_path / "ethos-0.2.0b14-cp314-cp314-macosx_14_0_arm64.whl"
    engine.write_bytes(engine_wheel_bytes("0.2.0b14"))
    path, digest = observer_wheel(engine, tmp_path / "observers")
    assert path == tmp_path / "observers" / digest / "ethos-0.2.0b14-py3-none-any.whl"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    assert observer_wheel(engine, tmp_path / "observers") == (path, digest)


@pytest.mark.skipif(OLDER is None or shutil.which("uv") is None, reason="no older Python or uv")
def test_an_older_interpreter_installs_and_runs_the_observer(tmp_path: Path) -> None:
    engine = tmp_path / "engine.whl"
    engine.write_bytes(engine_wheel_bytes("0.2.0b14"))
    wheel, digest = observer_wheel(engine, tmp_path / "observers")
    environment = tmp_path / "session"
    uv = ("uv", "--offline", "--no-config", "--quiet")
    subprocess.run((*uv, "venv", "--python", str(OLDER), str(environment)), check=True)
    python = environment / "bin/python"
    requirement = f"ethos @ {wheel.as_uri()}#sha256={digest}"
    install = ("pip", "install", "--python", str(python), "--no-deps", requirement)
    subprocess.run((*uv, *install), check=True)
    configuration = tmp_path / "ruff.toml"
    configuration.write_text("line-length = 100\n")
    record = tmp_path / "runtime.json"
    observer = ("-m", "ethos.domain.quality.nox", "run", "--runtime-output", str(record))
    launch = ("--session", "lint-3.12", "--configuration", str(configuration), "--", "true")
    completed = subprocess.run(
        (str(python), "-B", "-I", *observer, *launch), cwd=tmp_path, check=False
    )
    assert completed.returncode == 0
    recorded = record.read_text()
    assert '"launches": 1' in recorded
    assert str(environment) in recorded


def _without_metadata() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as wheel:
        wheel.writestr("ethos/__init__.py", "")
    return buffer.getvalue()
