"""Derive the Python runtime observer's own wheel from a verified runtime wheel.

The observer runs in a managed repository's session child, whatever that child's interpreter, so
it is not delivered as the engine wheel, whose `Requires-Python` is the engine's. Its entries are
the engine wheel's bytes; the packing is deterministic, so one runtime wheel derives one digest.
"""

from __future__ import annotations

import base64
import hashlib
import io
import zipfile
import zlib
from typing import TYPE_CHECKING

from ethos.adapters.store.content_addressed import write_content_addressed
from ethos.contracts.outcome import refusal

if TYPE_CHECKING:
    from pathlib import Path

# The observer modules and the package markers that make them importable, as the engine wheel
# holds them.
OBSERVER_ENTRIES = (
    "ethos/__init__.py",
    "ethos/domain/__init__.py",
    "ethos/domain/quality/__init__.py",
    "ethos/domain/quality/nox.py",
    "ethos/surface/__init__.py",
    "ethos/surface/pytest/__init__.py",
    "ethos/surface/pytest/plugin.py",
)
# The observer's own interpreter line; Ruff keeps the two modules at this target.
OBSERVER_REQUIRES_PYTHON = ">=3.9"
_TAG = "py3-none-any"
# A fixed time, mode and creator, and no compression, so the bytes depend on neither clock,
# host platform nor zlib.
_TIME = (1980, 1, 1, 0, 0, 0)
_MODE = 0o644 << 16
_UNIX = 3
# The general-purpose flag a member carries when its bytes are encrypted.
_ENCRYPTED = 0x1
_SOURCE_INVALID = "observer_wheel_source_invalid"
_COLLISION = "observer_wheel_collision"


def observer_wheel(
    engine_wheel: Path, store: Path, *, expected_digest: str | None = None
) -> tuple[Path, str]:
    """Return the observer wheel derived from `engine_wheel`, stored by digest, and its digest.

    `expected_digest` binds the bytes actually packed to the wheel that was verified: a file
    replaced between that check and this read is refused, never derived from.
    """
    engine = engine_wheel.read_bytes()
    if expected_digest is not None and hashlib.sha256(engine).hexdigest() != expected_digest:
        raise refusal(_SOURCE_INVALID)
    name, payload = observer_wheel_bytes(engine)
    digest = hashlib.sha256(payload).hexdigest()
    try:
        path = write_content_addressed(store / digest / name, payload, collision=_COLLISION)
    except ValueError as error:
        raise refusal(_COLLISION) from error
    return path, digest


def observer_wheel_bytes(engine: bytes) -> tuple[str, bytes]:
    """Pack the observer entries of one engine wheel into the observer's wheel file.

    Bytes that are not one readable engine wheel holding the observer entries are
    refused by one code: an absent or undecodable header, an encrypted member, a
    compression this interpreter does not implement and a corrupt stream alike.
    """
    try:
        with zipfile.ZipFile(io.BytesIO(engine)) as source:
            version = _version(source)
            entries = [(entry, _read(source, entry)) for entry in OBSERVER_ENTRIES]
    except (
        KeyError,
        UnicodeDecodeError,
        NotImplementedError,
        zipfile.BadZipFile,
        zlib.error,
    ) as error:
        raise refusal(_SOURCE_INVALID) from error
    info = f"ethos-{version}.dist-info"
    entries += [(f"{info}/METADATA", _metadata(version)), (f"{info}/WHEEL", _wheel())]
    record = "".join(f"{path},{_record_digest(data)},{len(data)}\n" for path, data in entries)
    entries.append((f"{info}/RECORD", f"{record}{info}/RECORD,,\n".encode()))
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as target:
        for path, data in entries:
            member = zipfile.ZipInfo(path, date_time=_TIME)
            member.create_system = _UNIX
            member.compress_type = zipfile.ZIP_STORED
            member.external_attr = _MODE
            target.writestr(member, data)
    return f"ethos-{version}-{_TAG}.whl", buffer.getvalue()


def _read(source: zipfile.ZipFile, name: str) -> bytes:
    """Read one member, refusing one this derivation cannot read."""
    if source.getinfo(name).flag_bits & _ENCRYPTED:
        raise refusal(_SOURCE_INVALID)
    return source.read(name)


def _version(source: zipfile.ZipFile) -> str:
    """Read the engine wheel's normalized version from its own metadata header."""
    names = [
        name
        for name in source.namelist()
        if name.count("/") == 1 and name.endswith(".dist-info/METADATA")
    ]
    if len(names) != 1:
        raise refusal(_SOURCE_INVALID)
    header = _read(source, names[0]).decode("utf-8").split("\n\n", 1)[0]
    fields: dict[str, str] = {}
    for line in header.splitlines():
        key, _, value = line.partition(": ")
        fields.setdefault(key, value)
    if fields.get("Name") != "ethos" or not fields.get("Version"):
        raise refusal(_SOURCE_INVALID)
    return fields["Version"]


def _metadata(version: str) -> bytes:
    return (
        "Metadata-Version: 2.1\n"
        "Name: ethos\n"
        f"Version: {version}\n"
        "Summary: The ETHOS Python runtime observer\n"
        f"Requires-Python: {OBSERVER_REQUIRES_PYTHON}\n"
    ).encode()


def _wheel() -> bytes:
    return f"Wheel-Version: 1.0\nGenerator: ethos\nRoot-Is-Purelib: true\nTag: {_TAG}\n".encode()


def _record_digest(data: bytes) -> str:
    encoded = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=")
    return f"sha256={encoded.decode('ascii')}"
