"""The observer wheel is derived deterministically and installs on an older interpreter."""

import hashlib
import io
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

from ethos.adapters.repo.runtime.materialization.observer_wheel import OBSERVER_ENTRIES
from ethos.adapters.repo.runtime.materialization.observer_wheel import observer_wheel
from ethos.adapters.repo.runtime.materialization.observer_wheel import observer_wheel_bytes
from tests.support.observer_wheel import engine_wheel_bytes

# Host interpreters that may be on the observer's line, oldest first.
_CANDIDATES = (
    "/opt/homebrew/bin/python3.9",
    "/opt/homebrew/bin/python3.10",
    "/opt/homebrew/bin/python3.11",
    "/opt/homebrew/bin/python3.12",
    "/opt/homebrew/bin/python3.13",
    "/usr/bin/python3",
)
_FIXED_TIME = (1980, 1, 1, 0, 0, 0)


def _older_interpreter() -> tuple[str, str]:
    """Return a host interpreter on the observer's line below the engine's, and its `major.minor`.

    Probed when the test runs, never at import, so collecting this module starts no process. The
    test is skipped when no interpreter from 3.9 until 3.14 answers, since the derived wheel
    declares `Requires-Python: >=3.9` and the engine's own line is 3.14.
    """
    for path in _CANDIDATES:
        if not Path(path).is_file():
            continue
        try:
            probe = subprocess.run(
                (path, "-I", "-c", "import sys; print('%d.%d' % sys.version_info[:2])"),
                capture_output=True,
                text=True,
                check=False,
                timeout=10,
            )
        except OSError, subprocess.TimeoutExpired:
            continue
        parts = probe.stdout.strip().split(".")
        if probe.returncode != 0 or len(parts) != 2 or not all(p.isdigit() for p in parts):
            continue
        version = (int(parts[0]), int(parts[1]))
        if (3, 9) <= version < (3, 14):
            return path, f"{version[0]}.{version[1]}"
    pytest.skip("no host interpreter on 3.9 to 3.13")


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


def test_every_member_records_the_unix_creator_whatever_the_host(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """ZipInfo's default creator follows the host, so a winning digest cannot inherit it."""
    monkeypatch.setattr(sys, "platform", "win32")
    payload = observer_wheel_bytes(engine_wheel_bytes("0.2.0b14"))[1]
    with zipfile.ZipFile(io.BytesIO(payload)) as wheel:
        assert {item.create_system for item in wheel.infolist()} == {3}


@pytest.mark.parametrize("name", ["other", ""])
def test_a_wheel_that_is_not_the_engine_derives_nothing(name: str) -> None:
    engine = engine_wheel_bytes("0.2.0b14", name=name) if name else _without_metadata()
    with pytest.raises(ValueError, match=r"^observer_wheel_source_invalid$"):
        observer_wheel_bytes(engine)


def test_an_undecodable_metadata_header_refuses() -> None:
    """A header this interpreter cannot decode is an unreadable source, not a crash."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as wheel:
        for entry in OBSERVER_ENTRIES:
            wheel.writestr(entry, "")
        wheel.writestr("ethos-0.2.0b14.dist-info/METADATA", b"Name: ethos\nVersion: \xff\n\n")
    with pytest.raises(ValueError, match=r"^observer_wheel_source_invalid$"):
        observer_wheel_bytes(buffer.getvalue())


def test_an_unsupported_compression_method_refuses() -> None:
    """A member compressed by a method this interpreter lacks is refused, not raised."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as wheel:
        for entry in OBSERVER_ENTRIES:
            wheel.writestr(entry, b"x" * 200)
        wheel.writestr("ethos-0.2.0b14.dist-info/METADATA", "Name: ethos\nVersion: 0.2.0b14\n\n")
    with pytest.raises(ValueError, match=r"^observer_wheel_source_invalid$"):
        observer_wheel_bytes(_with_unsupported_method(buffer.getvalue()))


def test_a_corrupt_compression_stream_refuses() -> None:
    """A member whose deflate stream cannot be decompressed is one unreadable source."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as wheel:
        for entry in OBSERVER_ENTRIES:
            member = zipfile.ZipInfo(entry, date_time=_FIXED_TIME)
            member.compress_type = zipfile.ZIP_DEFLATED
            wheel.writestr(member, b"x" * 200)
        wheel.writestr("ethos-0.2.0b14.dist-info/METADATA", "Name: ethos\nVersion: 0.2.0b14\n\n")
    with pytest.raises(ValueError, match=r"^observer_wheel_source_invalid$"):
        observer_wheel_bytes(_with_scrambled_first_member(buffer.getvalue()))


@pytest.mark.parametrize("member", ["ethos/__init__.py", "ethos-0.2.0b14.dist-info/METADATA"])
def test_an_encrypted_member_refuses(member: str) -> None:
    """A member flagged encrypted is refused before any read asks for a password."""
    engine = engine_wheel_bytes("0.2.0b14")
    with pytest.raises(ValueError, match=r"^observer_wheel_source_invalid$"):
        observer_wheel_bytes(_with_encrypted_flag(engine, member))


def test_the_stored_observer_wheel_is_named_by_its_digest(tmp_path: Path) -> None:
    engine = tmp_path / "ethos-0.2.0b14-cp314-cp314-macosx_14_0_arm64.whl"
    engine.write_bytes(engine_wheel_bytes("0.2.0b14"))
    path, digest = observer_wheel(engine, tmp_path / "observers")
    assert path == tmp_path / "observers" / digest / "ethos-0.2.0b14-py3-none-any.whl"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    assert observer_wheel(engine, tmp_path / "observers") == (path, digest)


def test_bytes_that_no_longer_carry_the_verified_digest_refuse(tmp_path: Path) -> None:
    """The packed bytes are bound to the verified wheel, so a replaced file derives nothing."""
    engine = tmp_path / "engine.whl"
    engine.write_bytes(engine_wheel_bytes("0.2.0b14"))
    with pytest.raises(ValueError, match=r"^observer_wheel_source_invalid$"):
        observer_wheel(engine, tmp_path / "observers", expected_digest="0" * 64)
    assert not (tmp_path / "observers").exists()


def test_an_older_interpreter_installs_and_runs_the_observer(tmp_path: Path) -> None:
    if shutil.which("uv") is None:
        pytest.skip("uv is not on PATH")
    interpreter, version = _older_interpreter()
    engine = tmp_path / "engine.whl"
    engine.write_bytes(engine_wheel_bytes("0.2.0b14"))
    wheel, digest = observer_wheel(engine, tmp_path / "observers")
    environment = tmp_path / "session"
    uv = ("uv", "--offline", "--no-config", "--quiet")
    subprocess.run((*uv, "venv", "--python", interpreter, str(environment)), check=True)
    python = environment / "bin/python"
    requirement = f"ethos @ {wheel.as_uri()}#sha256={digest}"
    install = ("pip", "install", "--python", str(python), "--no-deps", requirement)
    subprocess.run((*uv, *install), check=True)
    # Both modules ship in the wheel, so both must import on the observer's line.
    both = "import ethos.domain.quality.nox, ethos.surface.pytest.plugin"
    subprocess.run((str(python), "-B", "-I", "-c", both), check=True)
    configuration = tmp_path / "ruff.toml"
    configuration.write_text("line-length = 100\n")
    record = tmp_path / "runtime.json"
    observer = ("-m", "ethos.domain.quality.nox", "run", "--runtime-output", str(record))
    session = f"lint-{version}"
    launch = ("--session", session, "--configuration", str(configuration), "--", "true")
    completed = subprocess.run(
        (str(python), "-B", "-I", *observer, *launch), cwd=tmp_path, check=False
    )
    assert completed.returncode == 0
    recorded = record.read_text()
    assert f'"session": "{session}"' in recorded
    assert f'"version": [{version.replace(".", ", ")}, ' in recorded
    assert '"launches": 1' in recorded
    assert str(environment) in recorded


def _without_metadata() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as wheel:
        wheel.writestr("ethos/__init__.py", "")
    return buffer.getvalue()


def _central_records(engine: bytes) -> dict[str, tuple[int, int]]:
    """Return each member's local and central header offsets, read from the archive's records."""
    trailer = engine.rfind(b"PK\x05\x06")
    offset = int.from_bytes(engine[trailer + 16 : trailer + 20], "little")
    count = int.from_bytes(engine[trailer + 10 : trailer + 12], "little")
    records: dict[str, tuple[int, int]] = {}
    for _record in range(count):
        name = int.from_bytes(engine[offset + 28 : offset + 30], "little")
        extra = int.from_bytes(engine[offset + 30 : offset + 32], "little")
        comment = int.from_bytes(engine[offset + 32 : offset + 34], "little")
        member = engine[offset + 46 : offset + 46 + name].decode()
        local = int.from_bytes(engine[offset + 42 : offset + 46], "little")
        records[member] = (local, offset)
        offset += 46 + name + extra + comment
    return records


def _with_encrypted_flag(engine: bytes, member: str) -> bytes:
    """Set the encryption flag of one member in its local and central headers."""
    data = bytearray(engine)
    local, central = _central_records(engine)[member]
    for offset in (local + 6, central + 8):
        data[offset : offset + 2] = (
            int.from_bytes(data[offset : offset + 2], "little") | 1
        ).to_bytes(2, "little")
    return bytes(data)


def _with_unsupported_method(engine: bytes) -> bytes:
    """Name a compression method this interpreter lacks in the first member's two headers."""
    data = bytearray(engine)
    local, central = _central_records(engine)["ethos/__init__.py"]
    data[local + 8 : local + 10] = (99).to_bytes(2, "little")
    data[central + 10 : central + 12] = (99).to_bytes(2, "little")
    return bytes(data)


def _with_scrambled_first_member(engine: bytes) -> bytes:
    """Overwrite the compressed bytes of the first member, keeping every header and CRC intact."""
    data = bytearray(engine)
    start = 30 + int.from_bytes(data[26:28], "little") + int.from_bytes(data[28:30], "little")
    size = int.from_bytes(data[18:22], "little")
    data[start : start + size] = b"\xff" * size
    return bytes(data)
