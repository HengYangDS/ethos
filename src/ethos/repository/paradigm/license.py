"""A tracked license grant: one declared SPDX expression, linked and consistently stated.

The license a repository grants is its own choice, and so is its text: the paradigm does not judge
which license `LICENSE` holds. It names that license by one SPDX expression of SPDX License List or
`LicenseRef-` identifiers. The declaration is the `license` of the root `pyproject.toml`, else of
the root `package.json`, else `license` under `[release]` in the release binding, which declares
none beside a manifest. `package-lock.json` is npm's derived copy: it agrees and never declares.
The declaration is a reporting obligation: it entered inside the 0.2.0 law freeze, which arms no
new refusal, so its gaps are named and do not block until a later release arms it.
"""

import json
import posixpath
import tomllib
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

from packaging.licenses import InvalidLicenseExpression
from packaging.licenses import canonicalize_license_expression

from ethos.contracts.branch.roles import RELEASE_LICENSE_KEY
from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.gap import tracked_text
from ethos.repository.registry.docs.links import markdown_links

if TYPE_CHECKING:
    from collections.abc import Iterator
    from collections.abc import Mapping
    from pathlib import Path

    from ethos.contracts.paradigm.declaration import LicenseConventions
    from ethos.contracts.paradigm.declaration import RepositoryParadigm

# The manifests that may declare, in the order that gives the declaration, then the derived copy.
_DECLARING = ("pyproject.toml", "package.json")
_MANIFESTS = (*_DECLARING, "package-lock.json")
# npm's values that state a license without naming an expression.
_UNLICENSED = "UNLICENSED"
# The obligation of a declaration, which the paradigm contract lists as reporting.
_DECLARATION = "license-declaration"


def license_gaps(
    paradigm: RepositoryParadigm,
    root: Path,
    tracked: frozenset[str],
    release: Mapping[str, object],
    *,
    releasing: bool = False,
) -> Iterator[ParadigmGap]:
    """Judge the grant, its declaration, its public entry and every place that states a license.

    A repository that tags releases distributes its work, so it keeps a grant even when nothing
    declares a license.
    """
    conventions = paradigm.license
    carrier = conventions.carrier
    stated = _manifest_licenses(root, tracked)
    binding = _release_license(release)
    if carrier not in tracked:
        if releasing or binding is not None or any(map(_names_license, stated.values())):
            repair = f"add {carrier} with the text of the license the repository grants"
            yield ParadigmGap("license-grant", carrier, repair)
        return
    source = next((name for name in _DECLARING if _declares(stated.get(name))), None)
    release_path = paradigm.binding.path("release")
    expression = _expression(stated[source] if source is not None else binding)
    if not (tracked_text(root, carrier, tracked) or "").strip():
        named = f"the license {expression}" if expression else "the license the repository grants"
        yield ParadigmGap("license-grant", carrier, f"keep the text of {named} in {carrier}")
    if not _links_grant(root, conventions, tracked):
        repair = f"link {carrier} from {conventions.entry}"
        yield ParadigmGap("license-entry", conventions.entry, repair)
    yield from _declaration_gaps(
        stated, binding, source=source, carrier=carrier, release_path=release_path
    )
    if expression is not None:
        yield from _metadata_gaps(
            stated, expression, source=source, carrier=carrier, release_path=release_path
        )


def _declaration_gaps(
    stated: Mapping[str, object],
    binding: object,
    *,
    source: str | None,
    carrier: str,
    release_path: str,
) -> Iterator[ParadigmGap]:
    """Report a declaration that is missing, is no SPDX expression, or restates a manifest's."""
    key = f"{release_path}:release.{RELEASE_LICENSE_KEY}"
    if source is not None and binding is not None:
        repair = f"delete {RELEASE_LICENSE_KEY} from [release]; {source} declares the license"
        yield ParadigmGap(_DECLARATION, key, repair)
    declared = stated[source] if source is not None else binding
    if declared is None:
        repair = (
            f"declare the SPDX expression of the license that {carrier} grants as license in"
            " [project] of pyproject.toml, license in package.json, or license under [release] in"
            f" {release_path}"
        )
        yield ParadigmGap(_DECLARATION, carrier, repair)
    elif _expression(declared) is None:
        repair = (
            "declare one SPDX expression of SPDX License List or LicenseRef- identifiers,"
            f" not {declared!r}"
        )
        yield ParadigmGap(_DECLARATION, source or key, repair)


def _metadata_gaps(
    stated: Mapping[str, object],
    expression: str,
    *,
    source: str | None,
    carrier: str,
    release_path: str,
) -> Iterator[ParadigmGap]:
    """Report every place that states another license than the declared expression."""
    declarer = source or release_path
    for manifest, value in stated.items():
        if manifest != source and not _consistent(value, expression, carrier):
            repair = f"declare license {expression} in {manifest}, as {declarer} does"
            yield ParadigmGap("license-metadata", manifest, repair)


def _manifest_licenses(root: Path, tracked: frozenset[str]) -> dict[str, object]:
    """Return the license each tracked root package manifest states, by manifest."""
    owners = {
        manifest: _license_owner(manifest, tracked_text(root, manifest, tracked))
        for manifest in _MANIFESTS
    }
    return {
        manifest: owner["license"]
        for manifest, owner in owners.items()
        if isinstance(owner, dict) and "license" in owner
    }


def _license_owner(manifest: str, source: str | None) -> object:
    """Return the object or table that carries one root manifest's own license."""
    if source is None:
        return None
    try:
        if manifest == "pyproject.toml":
            return tomllib.loads(source).get("project")
        payload = json.loads(source)
    except json.JSONDecodeError, tomllib.TOMLDecodeError:
        return None
    if manifest == "package-lock.json" and isinstance(payload, dict):
        packages = payload.get("packages")
        return packages.get("") if isinstance(packages, dict) else None
    return payload


def _release_license(release: Mapping[str, object]) -> object:
    """Return the license that `[release]` declares, or None when it declares none."""
    table = release.get("release")
    return table.get(RELEASE_LICENSE_KEY) if isinstance(table, dict) else None


def _names_license(value: object) -> bool:
    """Return whether a manifest's value states a license at all, as npm's UNLICENSED does not."""
    return not (isinstance(value, str) and value == _UNLICENSED)


def _declares(value: object) -> bool:
    """Return whether a manifest's value is a declaration rather than npm's reference or refusal."""
    if value is None or not _names_license(value):
        return False
    return not (isinstance(value, str) and value.startswith("SEE LICENSE IN "))


def _expression(value: object) -> str | None:
    """Return the canonical SPDX expression of a declaration, or None when it is not one."""
    if not isinstance(value, str):
        return None
    try:
        return canonicalize_license_expression(value)
    except InvalidLicenseExpression:
        return None


def _consistent(value: object, expression: str, carrier: str) -> bool:
    """Accept the same SPDX expression, or npm's reference to the grant file itself."""
    return value == f"SEE LICENSE IN {carrier}" or _expression(value) == expression


def _links_grant(root: Path, conventions: LicenseConventions, tracked: frozenset[str]) -> bool:
    """Return whether the public entry links the grant by a relative destination."""
    entry = conventions.entry
    try:
        links = markdown_links(root / entry) if entry in tracked else []
    except OSError, UnicodeError:
        links = []
    for _line, target in links:
        parts = urlsplit(target)
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(entry), parts.path))
        if not parts.scheme and not parts.netloc and resolved == conventions.carrier:
            return True
    return False
