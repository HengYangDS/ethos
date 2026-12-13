"""The release age of supply updates: one value a repository, and each resolver's own setting.

A repository's value is the age its Mise configuration declares; one that declares none has the
paradigm's default. uv, npm and Renovate hold no default of their own, so each one that the
repository uses is compared where it reads its settings: for uv the file that the Mise environment
binds, else the manifest's own table; for npm the Mise environment itself, which outranks every npm
configuration file and leaves a developer's own one read. A setting is found
where its resolver reads it and compared as text in one form: `<N> hours` for uv and Renovate,
whole days for npm. A repository that declares zero hours owes no line.

A gap that the repair can fill names the value after its key, as `<carrier>:<key>=<value>`, and
the request that fills it: a line that is absent, or one already in that form. A value in any
other form is its author's: its gap names no value and the hand edit, so no repair overwrites it.

A tracked carrier that cannot be read is named as unread: it does not say that it holds no age,
so nothing is filled into it.

An exemption is an entry of a resolver's own list, written in the repository's configuration. The
paradigm holds no entry: it reads each list where its resolver reads it and shows it, and an entry
is no gap.

A wait for ETHOS's own release is the parameter `supply.ethos_release_age_seconds`, 0 unless the
binding declares more. ETHOS does not know when a release was published, so a declared wait is
shown and named, and holds no release.
"""

import json
import re
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.gap import toml_document
from ethos.repository.paradigm.gap import tracked_text
from ethos.repository.paradigm.repair import set_toml_value

if TYPE_CHECKING:
    from collections.abc import Iterator
    from collections.abc import Mapping
    from pathlib import Path

    from ethos.contracts.paradigm.declaration import EcosystemModule
    from ethos.contracts.paradigm.declaration import RepositoryParadigm

OBLIGATION = "release-age"
ETHOS_WAIT = "ethos_release_age_seconds"
_HOURS = re.compile(r"(0|[1-9]\d*)h")
_SPAN = re.compile(r"(0|[1-9]\d*) hours")
_DAYS = re.compile(r"0|[1-9]\d*")
_BOUND = re.compile(r"\{\{\s*config_root\s*\}\}/(.+)")
# A part of a bound path the fill can name, as Git and every file system read it alike: ASCII
# letters, digits, `_` and `-`, with dots only inside or leading; any other part, such as a Mise
# template, a shell variable, `..` or a name Git takes for `.git`, names no file the fill edits.
_PLAIN = re.compile(r"\.?[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*")
_HOURS_PER_DAY = 24
_NPM_AGE = "npm_config_min_release_age"
_NPM_EXCLUDE = "npm_config_min_release_age_exclude"
_FILL = f"ethos lane repair-paradigm --fill {OBLIGATION} --json"


def release_age_gaps(
    paradigm: RepositoryParadigm, root: Path, tracked: frozenset[str]
) -> Iterator[ParadigmGap]:
    """Report each resolver in use whose own setting does not hold the repository's release age."""
    carriers = {tool.id: tool.carrier for tool in paradigm.tool}
    modules = {module.id: module for module in paradigm.module}
    mise_path = carriers["mise"]
    mise = _settings(root, mise_path, tracked)
    if mise is None:
        yield _unread(mise_path, root, tracked)
        return
    hours = _declared_hours(mise, paradigm.toolchain.release_age_hours)
    if hours is None:
        carrier = f"{carriers['mise']}:settings.minimum_release_age"
        yield ParadigmGap(OBLIGATION, carrier, "declare the release age in whole hours, as in 24h")
        return
    if not hours:
        return
    declared_env = mise.get("env")
    if declared_env is not None and not isinstance(declared_env, dict):
        repair = f"write [env] in {mise_path} as one table; the product reads no other form"
        yield ParadigmGap(OBLIGATION, f"{mise_path}:env", repair)
        return
    env: Mapping[str, object] = declared_env if isinstance(declared_env, dict) else {}
    python, node = modules["python"], modules["node"]
    if python.lock in tracked:
        uv = _bound(env, "UV_CONFIG_FILE")
        if uv == "":
            yield _foreign(carriers["mise"], "UV_CONFIG_FILE")
        else:
            yield from _uv_gap(root, tracked, uv, python.manifest, hours)
    if node.lock in tracked:
        yield from _npm_gap(root, tracked, env, mise_path, hours)
    renovate = carriers["renovate"]
    if renovate in tracked:
        yield from _renovate_gap(root, tracked, renovate, hours)


def ethos_wait_gaps(paradigm: RepositoryParadigm, seconds: int) -> Iterator[ParadigmGap]:
    """Name a declared wait for ETHOS's own release: it is shown and holds no release yet."""
    if seconds:
        carrier = f"{paradigm.binding.path('rules')}:paradigm.supply.{ETHOS_WAIT}"
        repair = (
            f"keep or remove {ETHOS_WAIT}: {seconds} seconds, shown, holds no ETHOS release yet"
        )
        yield ParadigmGap(OBLIGATION, carrier, repair)


def release_age_exemptions(
    paradigm: RepositoryParadigm, root: Path, tracked: frozenset[str]
) -> dict[str, list[str]]:
    """Return each resolver's native exemption entries that the repository's tracked files hold."""
    carriers = {tool.id: tool.carrier for tool in paradigm.tool}
    modules = {module.id: module for module in paradigm.module}
    mise = _settings(root, carriers["mise"], tracked)
    # A list is read where the age is compared: an unread Mise file compares nothing, so it shows
    # nothing, and a resolver's list is read only when the repository uses that resolver.
    declared_env = mise.get("env") if mise is not None else None
    if mise is None or (declared_env is not None and not isinstance(declared_env, dict)):
        return {}
    # A list is shown where an age is compared: none at zero or with an age it cannot read.
    if not _declared_hours(mise, paradigm.toolchain.release_age_hours):
        return {}
    env: Mapping[str, object] = declared_env or {}
    lists = {
        "mise": _mise_excludes(mise),
        "uv": _uv_exemptions(root, tracked, env, modules["python"]),
        "npm": _npm_exemptions(env, tracked, modules["node"]),
        "renovate": _renovate_exemptions(_text(root, carriers["renovate"], tracked)),
    }
    return {resolver: entries for resolver, entries in lists.items() if entries}


def _uv_exemptions(
    root: Path, tracked: frozenset[str], env: Mapping[str, object], python: EcosystemModule
) -> list[str]:
    """Return the packages uv exempts, read where uv reads its settings, when uv is in use."""
    bound = _bound(env, "UV_CONFIG_FILE")
    if python.lock not in tracked or bound == "":
        return []
    packages = (_uv_settings(root, tracked, bound, python.manifest)[0] or {}).get(
        "exclude-newer-package"
    )
    return _pairs(packages) if isinstance(packages, dict) else []


def _npm_exemptions(
    env: Mapping[str, object], tracked: frozenset[str], node: EcosystemModule
) -> list[str]:
    """Return npm's exempted entries: npm splits the value at each blank line (npm 12.2.3)."""
    npm = env.get(_NPM_EXCLUDE) if node.lock in tracked else None
    entries = npm.split("\n\n") if isinstance(npm, str) else []
    return [entry.strip() for entry in entries if entry.strip()]


def _mise_excludes(mise: Mapping[str, object]) -> list[str]:
    """Return the sources that the Mise settings exclude from the release age."""
    settings = mise.get("settings")
    excluded = settings.get("minimum_release_age_excludes") if isinstance(settings, dict) else None
    return [str(entry) for entry in excluded] if isinstance(excluded, list) else []


def _pairs(table: Mapping[str, object]) -> list[str]:
    """Render a table's entries as `name=value`, a boolean as TOML writes it."""
    return [
        f"{name}={str(value).lower() if isinstance(value, bool) else value}"
        for name, value in sorted(table.items())
    ]


def _renovate_exemptions(text: str | None) -> list[str]:
    """Name every age a strict-JSON Renovate policy sets, by its own path in the policy."""
    try:
        policy = json.loads(text or "")
    except ValueError:
        return []
    return [f"{name}={value}" for name, value in _nested_ages(policy, "") if name]


def _nested_ages(value: object, path: str) -> Iterator[tuple[str, object]]:
    """Yield each `minimumReleaseAge` under a parsed policy with its path; the root is no entry."""
    if isinstance(value, dict):
        for key, nested in value.items():
            here = f"{path}.{key}" if path else str(key)
            if key == "minimumReleaseAge":
                yield path, nested
            else:
                yield from _nested_ages(nested, here)
    elif isinstance(value, list):
        for index, entry in enumerate(value):
            yield from _nested_ages(entry, f"{path}[{index}]")


def _declared_hours(mise: Mapping[str, object], default: int) -> int | None:
    """Return the repository's age in hours: its Mise setting, else the default; None if unread."""
    settings = mise.get("settings")
    declared = settings.get("minimum_release_age") if isinstance(settings, dict) else None
    if declared is None:
        return default
    if declared == "0s":
        return 0
    match = _HOURS.fullmatch(declared) if isinstance(declared, str) else None
    return int(match[1]) if match else None


def _bound(env: Mapping[str, object], name: str) -> str | None:
    """Return the repository file that the Mise environment binds under a name.

    None when the name is unbound; empty when it is bound in another form than
    `{{config_root}}/<path>` with a path inside the repository, which names no file to read.
    """
    value = env.get(name)
    if value is None:
        return None
    match = _BOUND.fullmatch(value) if isinstance(value, str) else None
    parts = match[1].split("/") if match else [""]
    # A `.` part before the last names the same directory; a last `.` or an empty part names none.
    named = [part for part in parts[:-1] if part != "."] + parts[-1:]
    plain = all(_PLAIN.fullmatch(part) and part.lower() != ".git" for part in named)
    return "/".join(named) if plain else ""


def _foreign(mise: str, name: str) -> ParadigmGap:
    """Name a binding in a form that names no repository file; no repair overwrites it."""
    repair = (
        f"bind {name} as {{{{config_root}}}}/<path inside the repository>, each part ASCII"
        " letters, digits, _ and -, with a leading dot or single dots inside"
    )
    return ParadigmGap(OBLIGATION, f"{mise}:env.{name}", repair)


def _uv_gap(
    root: Path, tracked: frozenset[str], settings: str | None, manifest: str, hours: int
) -> Iterator[ParadigmGap]:
    """Compare uv's setting: the bound settings file's top level, else the manifest's own table."""
    wanted = f"{hours} hours"
    held, carrier = _uv_settings(root, tracked, settings, manifest)
    if held is None:
        yield _unread(settings or manifest, root, tracked)
        return
    age = held.get("exclude-newer")
    if age != wanted:
        key = f"{carrier}exclude-newer"
        if (age is None or (isinstance(age, str) and _SPAN.fullmatch(age))) and _writable(
            root, tracked, key, wanted
        ):
            yield ParadigmGap(OBLIGATION, f"{key}={wanted}", _FILL)
        else:
            repair = f'set exclude-newer = "{wanted}", then run mise exec -- uv lock'
            yield ParadigmGap(OBLIGATION, key, repair)


def _uv_settings(
    root: Path, tracked: frozenset[str], settings: str | None, manifest: str
) -> tuple[Mapping[str, object] | None, str]:
    """Return the table uv reads its settings from, None if unread, and its carrier prefix."""
    if settings is not None:
        return _settings(root, settings, tracked), f"{settings}:"
    document = _settings(root, manifest, tracked)
    tool = document.get("tool") if document is not None else None
    uv = tool.get("uv") if isinstance(tool, dict) else None
    return (
        None if document is None else uv if isinstance(uv, dict) else {}
    ), f"{manifest}:tool.uv."


def _settings(root: Path, path: str, tracked: frozenset[str]) -> dict[str, object] | None:
    """Parse a TOML carrier; None when it is tracked and cannot be read, empty when it is absent."""
    text = _text(root, path, tracked)
    if text is None:
        present = path in tracked or (root / path).exists() or _linked(root, path)
        return None if present else {}
    return toml_document(text)


def _unread(carrier: str, root: Path, tracked: frozenset[str]) -> ParadigmGap:
    """Name a carrier whose age could not be read; nothing is filled into it or read from it.

    A carrier that is present in the working tree and not tracked is not absent: its text is
    never read, shown or edited, and the repair asks for the tracking first.
    """
    if _linked(root, carrier):
        repair = f"replace the link on the way to {carrier} with a tracked file, so its age is read"
    elif carrier not in tracked and (root / carrier).is_file():
        repair = f"track {carrier}, so its release age is read"
    else:
        repair = f"restore a readable {carrier}, so its release age is read"
    return ParadigmGap(OBLIGATION, carrier, repair)


def _writable(root: Path, tracked: frozenset[str], carrier: str, value: str) -> bool:
    """Whether the fill can set `<path>:<key>` in place, else the gap asks for a hand edit.

    The fill edits a tracked file with LF line endings that no link leads to, and creates none:
    which new paths a repository admits is its prewrite's to decide. It tries its own edit on the
    text it reads: a table in another form, such as an inline table or a dotted key, or a leading
    byte-order mark, it cannot set.
    """
    path, _, key = carrier.partition(":")
    if path not in tracked or _linked(root, path):
        return False
    try:
        text = (root / path).read_bytes().decode("utf-8")
    except OSError, UnicodeError:
        return False
    return "\r" not in text and set_toml_value(text, key, value) is not None


def _text(root: Path, path: str, tracked: frozenset[str]) -> str | None:
    """Read a tracked carrier's own text: Git tracks a link, not the text a link leads to."""
    return None if _linked(root, path) else tracked_text(root, path, tracked)


def _linked(root: Path, path: str) -> bool:
    """Whether a link leads to a repository path; Git tracks nothing through one."""
    parts = PurePosixPath(path).parts
    return any(root.joinpath(*parts[:depth]).is_symlink() for depth in range(1, len(parts) + 1))


def _npm_gap(
    root: Path, tracked: frozenset[str], env: Mapping[str, object], mise: str, hours: int
) -> Iterator[ParadigmGap]:
    """Compare npm's age in the Mise environment, the one place every npm under Mise reads first.

    npm reads its environment names in any case and takes the spelling set last, so a second
    spelling of either key beside the lower-case one is named for removal and never filled.
    Without the Mise file npm runs outside Mise, and creating the file would hand the toolchain
    to Mise, so nothing is filled there.
    """
    for name in sorted(env):
        if name.lower() in {_NPM_AGE, _NPM_EXCLUDE} and name not in {_NPM_AGE, _NPM_EXCLUDE}:
            repair = f"remove {name} from [env] in {mise}; npm reads only one spelling"
            yield ParadigmGap(OBLIGATION, f"{mise}:env.{name}", repair)
    wanted = str(-(-hours // _HOURS_PER_DAY))
    held = env.get(_NPM_AGE)
    if held != wanted:
        key = f"{mise}:env.{_NPM_AGE}"
        if mise not in tracked:
            repair = (
                f"npm runs outside Mise here; {mise} holds its age once Mise owns the toolchain"
            )
            yield ParadigmGap(OBLIGATION, key, repair)
        elif (held is None or (isinstance(held, str) and _DAYS.fullmatch(held))) and _writable(
            root, tracked, key, wanted
        ):
            yield ParadigmGap(OBLIGATION, f"{key}={wanted}", _FILL)
        else:
            repair = f'set {_NPM_AGE} = "{wanted}" under [env] in {mise}'
            yield ParadigmGap(OBLIGATION, key, repair)


def _renovate_gap(
    root: Path, tracked: frozenset[str], carrier: str, hours: int
) -> Iterator[ParadigmGap]:
    """Renovate holds the age at its root; a fix for an advisory waits for nothing."""
    wanted = f"{hours} hours"
    text = _text(root, carrier, tracked)
    if text is None:
        yield _unread(carrier, root, tracked)
        return
    try:
        policy = json.loads(text)
    except ValueError:
        repair = f"write {carrier} in the JSON subset of JSON5, so its release age is read"
        yield ParadigmGap(OBLIGATION, carrier, repair)
        return
    if not isinstance(policy, dict) or policy.get("minimumReleaseAge") != wanted:
        repair = f'set minimumReleaseAge to "{wanted}" at the root'
        yield ParadigmGap(OBLIGATION, f"{carrier}:minimumReleaseAge", repair)
