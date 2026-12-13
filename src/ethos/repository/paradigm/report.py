"""Repository paradigm conformance over one repository's tracked paths.

Every obligation is decided from the tracked path set and the tracked carriers it
names. A gap carries its carrier, the violated obligation and the canonical repair.
"""

import json
import posixpath
import re
import tomllib
from typing import TYPE_CHECKING

from packaging.specifiers import InvalidSpecifier
from packaging.specifiers import Specifier

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.contracts.verdict import close_verdict
from ethos.repository.paradigm.documents import document_gaps
from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.gap import tracked_text
from ethos.repository.paradigm.license import license_gaps
from ethos.repository.paradigm.names import authored_name_gaps
from ethos.repository.paradigm.names import identifier_names
from ethos.repository.paradigm.names import name_path_gaps
from ethos.repository.paradigm.openspec import openspec_gaps
from ethos.repository.paradigm.orchestration import orchestration_gaps
from ethos.repository.paradigm.orchestration import pipeline_proof_gaps
from ethos.repository.paradigm.packages import package_docstring_gaps
from ethos.repository.paradigm.parameters import parameter_resolution
from ethos.repository.paradigm.pipelines import pipeline_model_gaps
from ethos.repository.paradigm.records import record_binding_gaps
from ethos.repository.paradigm.release import release_binding_gaps
from ethos.repository.paradigm.repair import paradigm_next_action
from ethos.repository.paradigm.rules import rules_binding_gaps
from ethos.repository.paradigm.scripts import tracked_script_gaps
from ethos.repository.paradigm.size import code_size_gaps
from ethos.repository.paradigm.toolchain import toolchain_gaps
from ethos.repository.paradigm.workspace import workspace_gaps
from ethos.repository.registry.docs.registry import verified_originals
from ethos.repository.release.changelog import changelog_errors
from ethos.repository.release.changelog import preamble_errors
from ethos.repository.release.publication import RETIRED_PEER_FIELDS
from ethos.repository.release.publication import RETIRED_PUBLICATION_FIELDS

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Iterable
    from collections.abc import Iterator
    from collections.abc import Mapping
    from pathlib import Path

    from ethos.contracts.paradigm.declaration import EcosystemModule
    from ethos.contracts.paradigm.declaration import FormatterBinding
    from ethos.contracts.paradigm.declaration import ReleaseConventions
    from ethos.contracts.paradigm.declaration import RepositoryParadigm
    from ethos.repository.paradigm.names import IdentifierNames
    from ethos.repository.registry.docs.registry import DocumentOrigins

_KEBAB = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_NPM_DEPENDENCY_FIELDS = (
    "dependencies",
    "devDependencies",
    "optionalDependencies",
    "peerDependencies",
)


def repository_paradigm_report(
    root: Path,
    *,
    tracked_paths: tuple[str, ...],
    received_paths: Iterable[str] = (),
    line_endings: Mapping[str, tuple[str, str]] | None,
    retained_origins: DocumentOrigins | None = None,
) -> dict[str, object]:
    """Evaluate the shared repository paradigm over one repository's tracked paths.

    Received paths, which Git attributes mark vendored or generated, keep their names, and the
    retained originals that the observation verifies are no authored documents.
    Line endings are each tracked path's effective Git `text` and `eol` attributes; None
    means Git did not report them.
    """
    paradigm = load_repository_paradigm()
    tracked = frozenset(tracked_paths)
    received = frozenset(received_paths)
    # A verified retained original is no authored document; its bytes are the observer's.
    authored = tracked - verified_originals(root, retained_origins)
    rules = tracked_text(root, paradigm.binding.path("rules"), tracked)
    parameters = parameter_resolution(rules, paradigm)
    release = _release_binding(paradigm, root, tracked)
    identifiers = identifier_names(root, tracked)
    gaps = [
        *_root_gaps(paradigm, tracked),
        *_binding_gaps(paradigm, tracked),
        *_normalization_gaps(paradigm, root, tracked, line_endings),
        *license_gaps(paradigm, root, tracked, release, releasing=bool(_release_tags(release))),
        *_configuration_gaps(paradigm, tracked),
        *_embedded_policy_gaps(paradigm, root, tracked),
        *_module_gaps(paradigm, root, tracked),
        *package_docstring_gaps(root, tracked - received),
        *parameters.gaps,
        *code_size_gaps(
            paradigm, root, tracked - received, parameters.values["size"]["code_effective_lines"]
        ),
        *_formatter_gaps(paradigm, root, authored),
        *document_gaps(paradigm, root, authored),
        *openspec_gaps(paradigm, root, tracked),
        *_peer_remote_gaps(paradigm, release),
        *_publication_declaration_gaps(paradigm, release),
        *workspace_gaps(paradigm, root, tracked),
        *record_binding_gaps(paradigm, root, tracked, rules),
        *rules_binding_gaps(paradigm, rules),
        *_release_gaps(paradigm, root, tracked, release),
        *release_binding_gaps(paradigm, release),
        *dict.fromkeys(identifiers.gaps),
        *authored_name_gaps(paradigm, authored, received, identifiers),
        *pipeline_model_gaps(paradigm, tracked),
        *pipeline_proof_gaps(paradigm, root, tracked),
        *toolchain_gaps(paradigm, root, tracked),
        *tracked_script_gaps(paradigm, root, tracked),
        *orchestration_gaps(paradigm, root, tracked),
    ]
    # A reporting obligation is named and does not block; only an armed one is required.
    armed = [gap for gap in gaps if paradigm.armed(gap.obligation)]
    required = [gap.required_gap for gap in armed]
    return {
        "verdict": close_verdict("pass", required_gaps=tuple(required)),
        "paradigm": paradigm.id,
        "gaps": [gap._asdict() for gap in gaps],
        "required_gaps": required,
        "reported_gaps": [gap.required_gap for gap in gaps if not paradigm.armed(gap.obligation)],
        "deviations": list(parameters.deviations),
        "name_admissions": identifiers.admissions,
        "next_action": paradigm_next_action(root, armed),
    }


def paradigm_path_gaps(
    path: str, *, received: bool = False, identifiers: Callable[[], IdentifierNames] | None = None
) -> tuple[ParadigmGap, ...]:
    """Return the paradigm gaps that creating one tracked path would introduce.

    Every module's root entries are admitted here: whether a manifest applies is decided
    over the whole tree by the report. A received path keeps its name, and so does a file whose
    name a declared identifier repeats; `identifiers` reads that evidence when a name needs it.
    """
    paradigm = load_repository_paradigm()
    tracked = frozenset({path})
    return (
        *_root_entry_gaps(paradigm, tracked, _admitted_root_entries(paradigm, paradigm.module)),
        *_binding_gaps(paradigm, tracked),
        *_configuration_gaps(paradigm, tracked),
        *name_path_gaps(paradigm, path, received=received, identifiers=identifiers),
    )


def _admitted_root_entries(
    paradigm: RepositoryParadigm, modules: Iterable[EcosystemModule]
) -> frozenset[str]:
    """Return the catalogued root entries plus the given modules' manifest, lock and runners."""
    catalog = paradigm.root
    return frozenset(
        {
            *catalog.entry_documents,
            *catalog.protocol_files,
            *catalog.forge_entries,
            *catalog.governance_roots,
            *(
                name
                for module in modules
                for name in (module.manifest, module.lock, *module.runner_entries)
            ),
        }
    )


def _root_entry_gaps(
    paradigm: RepositoryParadigm, tracked: frozenset[str], admitted: frozenset[str]
) -> Iterator[ParadigmGap]:
    """Admit only catalogued protocol entries at the root; non-dot directories are product-owned."""
    entries = {path.split("/", 1)[0]: "/" in path for path in tracked}
    for entry, directory in sorted(entries.items()):
        if entry in admitted or (directory and not entry.startswith(".")):
            continue
        carrier = paradigm.canonical_carrier(entry)
        repair = (
            f"move {entry} to {carrier} and pass it to its tool explicitly"
            if carrier
            else f"remove {entry} from the root or move it under a product directory"
        )
        yield ParadigmGap("root-catalog", entry, repair)


def _root_gaps(paradigm: RepositoryParadigm, tracked: frozenset[str]) -> Iterator[ParadigmGap]:
    """Report unadmitted root entries and missing required entry documents."""
    applied = [module for module in paradigm.module if module.manifest in tracked]
    yield from _root_entry_gaps(paradigm, tracked, _admitted_root_entries(paradigm, applied))
    for document in paradigm.root.required_documents:
        if document not in tracked:
            yield ParadigmGap("entry-documents", document, f"add {document} at the root")


def _binding_gaps(paradigm: RepositoryParadigm, tracked: frozenset[str]) -> Iterator[ParadigmGap]:
    """Admit only the ETHOS-defined binding files under the binding root."""
    prefix = f"{paradigm.binding.root}/"
    files = set(paradigm.binding.files.values())
    for path in sorted(tracked):
        if path.startswith(prefix) and path.removeprefix(prefix) not in files:
            yield ParadigmGap(
                "binding-files",
                path,
                f"move {path} into an ETHOS binding file or remove it",
            )


def _configuration_gaps(
    paradigm: RepositoryParadigm, tracked: frozenset[str]
) -> Iterator[ParadigmGap]:
    """Admit only consumed configuration, grouped by consuming tool or repository check."""
    plane = paradigm.configuration
    prefix = f"{plane.root}/"
    owners = paradigm.owner_directories()
    for path in sorted(entry for entry in tracked if entry.startswith(prefix)):
        parts = path.removeprefix(prefix).split("/")
        if path.endswith(".md"):
            yield ParadigmGap(
                "configuration-carrier", path, f"move {path} out of {prefix} into the documentation"
            )
        elif parts[0] in plane.planes or "/".join(parts) in plane.files:
            continue
        elif parts[0] not in plane.owner_groups or len(parts) < 3:
            groups = "|".join(plane.owner_groups)
            yield ParadigmGap(
                "configuration-group",
                path,
                f"move {path} under {prefix}<{groups}>/<owner>/ or a toolchain root",
            )
        elif not _KEBAB.fullmatch(parts[1]):
            yield ParadigmGap(
                "configuration-owner", path, f"name {prefix}{parts[0]}/{parts[1]} in kebab-case"
            )
        else:
            yield from _owner_file_gaps(paradigm, owners, path, parts)


def _owner_file_gaps(
    paradigm: RepositoryParadigm,
    owners: dict[str, tuple[frozenset[str], bool]],
    path: str,
    parts: list[str],
) -> Iterator[ParadigmGap]:
    """Keep a tool's native names in its own directory and repository parameters in policy."""
    directory = posixpath.join(paradigm.configuration.root, parts[0], parts[1])
    admitted, nested = owners.get(directory, (frozenset(), False))
    basename = parts[-1]
    if len(parts) == 3 and basename in admitted | {paradigm.configuration.policy}:
        return
    if nested and len(parts) > 3:
        return
    carrier = paradigm.native_carrier(basename)
    if carrier and carrier == path:
        return
    if carrier:
        yield ParadigmGap("configuration-owner", path, f"move {path} to {carrier}")
    else:
        yield ParadigmGap(
            "configuration-carrier",
            path,
            f"keep only native {parts[1]} configuration or {directory}/"
            f"{paradigm.configuration.policy} in {directory}/",
        )


def _embedded_policy_gaps(
    paradigm: RepositoryParadigm, root: Path, tracked: frozenset[str]
) -> Iterator[ParadigmGap]:
    """Keep tool policy that a tool reads from an explicit file out of package manifests."""
    project = tracked_text(root, "pyproject.toml", tracked)
    try:
        tables = tomllib.loads(project).get("tool", {}) if project is not None else {}
    except tomllib.TOMLDecodeError:
        tables = {}
    package = tracked_text(root, "package.json", tracked)
    try:
        keys = json.loads(package) if package is not None else {}
    except json.JSONDecodeError:
        keys = {}
    for tool in paradigm.tool:
        for table in tool.manifest_tables:
            if isinstance(tables, dict) and table in tables:
                yield ParadigmGap(
                    "embedded-policy",
                    f"pyproject.toml:tool.{table}",
                    f"move [tool.{table}] to {tool.carrier} and pass it explicitly",
                )
        for key in tool.package_keys:
            if isinstance(keys, dict) and key in keys:
                yield ParadigmGap(
                    "embedded-policy",
                    f"package.json:{key}",
                    f"move the package.json {key} key to {tool.carrier} and pass it explicitly",
                )


def _normalization_gaps(
    paradigm: RepositoryParadigm,
    root: Path,
    tracked: frozenset[str],
    line_endings: Mapping[str, tuple[str, str]] | None,
) -> Iterator[ParadigmGap]:
    """Require UTF-8, LF line endings and a final newline in both declaration carriers.

    Under a conforming declaration each tracked file must also check out with LF, or keep
    its bytes as -text, by the attributes Git resolves, so a later or nested pattern counts.
    """
    rule = paradigm.normalization.gitattributes
    attributes = tracked_text(root, ".gitattributes", tracked)
    declared = [" ".join(line.split()) for line in (attributes or "").splitlines()]
    catch_all = [line for line in declared if line.split(" ", 1)[0] == "*"]
    if not catch_all or catch_all[-1] != rule:
        yield ParadigmGap(
            "text-normalization",
            ".gitattributes",
            f"declare `{rule}` as the last pattern for every file in .gitattributes",
        )
    elif line_endings is None:
        repair = "let Git report the text and eol attributes of every tracked file"
        yield ParadigmGap("line-ending", ".gitattributes", repair)
    else:
        for path in sorted(tracked):
            text, eol = line_endings.get(path, ("unspecified", "unspecified"))
            if text != "unset" and (text not in {"set", "auto"} or eol != "lf"):
                repair = (
                    f"check out {path} with LF on every host: drop the attribute that overrides"
                    " its text or eol, or mark it -text to keep its exact bytes"
                )
                yield ParadigmGap("line-ending", path, repair)
    expected = paradigm.normalization.editorconfig.model_dump()
    editor = tracked_text(root, ".editorconfig", tracked)
    defaults = editor_defaults(editor) if editor is not None else {}
    if any(defaults.get(key) != value for key, value in expected.items()):
        settings = ", ".join(f"{key} = {value}" for key, value in expected.items())
        yield ParadigmGap(
            "text-normalization", ".editorconfig", f"declare {settings} under [*] in .editorconfig"
        )


def _module_gaps(
    paradigm: RepositoryParadigm, root: Path, tracked: frozenset[str]
) -> Iterator[ParadigmGap]:
    """Lock every applied ecosystem module and keep the declared language floor."""
    for module in paradigm.module:
        if module.manifest not in tracked:
            continue
        source = tracked_text(root, module.manifest, tracked)
        if source is None:
            yield ParadigmGap(
                "module-lock", module.manifest, f"restore a readable {module.manifest}"
            )
            continue
        if module.lock not in tracked and _requires_lock(module, source):
            yield ParadigmGap(
                "module-lock", module.manifest, f"lock {module.manifest} with {module.lock}"
            )
        if module.version_key and not _lower_bound(source, module.version_key):
            yield ParadigmGap(
                "module-floor",
                module.manifest,
                f"declare {module.version_key} with one lower bound >= a version",
            )


def _formatter_gaps(
    paradigm: RepositoryParadigm, root: Path, tracked: frozenset[str]
) -> Iterator[ParadigmGap]:
    """Hold a repository's own formatter carrier to the common settings ETHOS ships as baseline."""
    carriers = {tool.id: tool.carrier for tool in paradigm.tool}
    authored = [path for path in tracked if not path.startswith(paradigm.immutable_roots)]
    for formatter in paradigm.formatter:
        carrier = carriers[formatter.tool]
        source = tracked_text(root, carrier, tracked)
        if source is None or not any(path.endswith(formatter.suffixes) for path in authored):
            continue
        try:
            declared = tomllib.loads(source)
        except tomllib.TOMLDecodeError:
            declared = {}
        for key, expected in _expected_settings(formatter, declared).items():
            if _declared_setting(declared, key) != expected:
                yield ParadigmGap(
                    "formatter-setting",
                    f"{carrier}:{key}",
                    f"set {key} to {expected!r} in {carrier}",
                )


def _release_binding(
    paradigm: RepositoryParadigm, root: Path, tracked: frozenset[str]
) -> Mapping[str, object]:
    """Read the release binding once; the release policy report owns an unreadable one."""
    source = tracked_text(root, paradigm.binding.path("release"), tracked)
    try:
        return tomllib.loads(source) if source is not None else {}
    except tomllib.TOMLDecodeError:
        return {}


def _release_tags(declared: Mapping[str, object]) -> object:
    """Return the release tags the binding protects; a repository without them tags no release."""
    protected = declared.get("protected_refs", {})
    return protected.get("tags") if isinstance(protected, dict) else None


def _peer_remote_gaps(
    paradigm: RepositoryParadigm, declared: Mapping[str, object]
) -> Iterator[ParadigmGap]:
    """Name each peer's remote after the peer; only a sole peer may keep its clone's name."""
    publication = declared.get("publication", {})
    peers = publication.get("peers", []) if isinstance(publication, dict) else []
    named = [
        peer
        for peer in (peers if isinstance(peers, list) else ())
        if isinstance(peer, dict) and isinstance(peer.get("id"), str)
    ]
    for peer in named:
        identity, remote = peer["id"], peer.get("git_remote")
        if remote != identity and (len(named) > 1 or remote != paradigm.release.clone_remote):
            yield ParadigmGap(
                "peer-remote",
                f"{paradigm.binding.path('release')}:publication.peers.{identity}",
                f'set git_remote = "{identity}" and run git remote rename {remote} {identity}',
            )


def _publication_declaration_gaps(
    paradigm: RepositoryParadigm, declared: Mapping[str, object]
) -> Iterator[ParadigmGap]:
    """Name each retired publication field by its carrier; a gap never repeats a value."""
    publication = declared.get("publication", {})
    if not isinstance(publication, dict):
        return
    carrier = paradigm.binding.path("release")
    for field in RETIRED_PUBLICATION_FIELDS:
        if field in publication:
            yield ParadigmGap(
                "publication-declaration",
                f"{carrier}:publication.{field}",
                f"remove {field} with ethos lane repair-paradigm --apply; "
                "publish admits the proof Attestation instead",
            )
    peers = publication.get("peers", [])
    for peer in peers if isinstance(peers, list) else ():
        identity = peer.get("id", peer.get("provider")) if isinstance(peer, dict) else None
        for field in RETIRED_PEER_FIELDS if isinstance(identity, str) else ():
            if field in peer:
                yield ParadigmGap(
                    "publication-declaration",
                    f"{carrier}:publication.peers.{identity}.{field}",
                    f"remove {field} with ethos lane repair-paradigm --apply; review "
                    "observation reads the peer's web repository from local Git metadata",
                )


def _release_gaps(
    paradigm: RepositoryParadigm,
    root: Path,
    tracked: frozenset[str],
    declared: Mapping[str, object],
) -> Iterator[ParadigmGap]:
    """Keep one version source and one changelog grammar, and the tag pattern when releasing.

    Every governed repository keeps a version identity; only the tag check needs release tags.
    """
    release = paradigm.binding.path("release")
    conventions = paradigm.release
    tags = _release_tags(declared)
    if tags and tags != [conventions.tag_pattern]:
        yield ParadigmGap(
            "release-tags",
            f"{release}:protected_refs.tags",
            f'tag releases as ["{conventions.tag_pattern}"] followed by a SemVer version',
        )
    project = tracked_text(root, "pyproject.toml", tracked)
    try:
        section = tomllib.loads(project).get("project", {}) if project is not None else {}
    except tomllib.TOMLDecodeError:
        section = {}
    package = tracked_text(root, "package.json", tracked)
    try:
        manifest = json.loads(package) if package is not None else {}
    except json.JSONDecodeError:
        manifest = {}
    declared_versions = [
        str(source["version"])
        for source in (section, manifest)
        if isinstance(source, dict) and isinstance(source.get("version"), str)
    ]
    if conventions.version_file not in tracked:
        # No repair chooses a version: without VERSION a manifest's version is the only source.
        named = (
            f" with {declared_versions[0]}, the version a manifest declares"
            if declared_versions
            else ""
        )
        yield ParadigmGap(
            "version-source",
            conventions.version_file,
            f"add {conventions.version_file}{named} as the only version source",
        )
    else:
        # A manifest that needs a literal version projects VERSION when it repeats it exactly.
        projected = (tracked_text(root, conventions.version_file, tracked) or "").strip()
        if isinstance(section, dict) and section.get("version", projected) != projected:
            yield ParadigmGap(
                "version-source",
                "pyproject.toml:project.version",
                f"repeat {conventions.version_file} or declare the version dynamic and read it"
                f" from {conventions.version_file}",
            )
        if isinstance(manifest, dict) and manifest.get("version", projected) != projected:
            yield ParadigmGap(
                "version-source",
                "package.json:version",
                f"repeat {conventions.version_file} or drop the version; it is the one version"
                " source",
            )
    yield from _changelog_gaps(conventions, tracked_text(root, conventions.changelog, tracked))


def _changelog_gaps(conventions: ReleaseConventions, text: str | None) -> Iterator[ParadigmGap]:
    """Project the common parsed release-note contract as a repository gap."""
    if text is None:
        yield ParadigmGap(
            "changelog", conventions.changelog, f"add {conventions.changelog} (Keep a Changelog)"
        )
        return
    if errors := changelog_errors(text):
        repair = f"correct {conventions.changelog}: {', '.join(errors)}"
        yield ParadigmGap("changelog", conventions.changelog, repair)
    if preamble_errors(text):
        repair = f"write {conventions.changelog} preamble as: {conventions.changelog_preamble}"
        yield ParadigmGap("changelog-preamble", conventions.changelog, repair)


def _expected_settings(formatter: FormatterBinding, declared: object) -> dict[str, object]:
    """The fixed settings, and each declared key at its own value or, without one, its default.

    A value of another kind than the default, or an empty text, is no declaration, so its gap and
    repair stay. The kind is compared exactly, so a boolean is not taken for a number.
    """
    own = {key: _declared_setting(declared, key) for key in formatter.declared}
    kept = {
        key: value
        for key, value in own.items()
        if type(value) is type(formatter.declared[key]) and value != ""
    }
    return {**formatter.settings, **formatter.declared, **kept}


def _declared_setting(declared: object, key: str) -> object:
    """Read one dotted formatter setting from its native declaration."""
    for part in key.split("."):
        declared = declared.get(part) if isinstance(declared, dict) else None
    return declared


def _requires_lock(module: EcosystemModule, source: str) -> bool:
    """Return whether the manifest declares what its lock must resolve."""
    if module.lock_scope == "manifest":
        return True
    if module.id == "go":
        return any(line.strip().startswith("require") for line in source.splitlines())
    try:
        manifest = json.loads(source)
    except json.JSONDecodeError:
        return True
    return not isinstance(manifest, dict) or any(
        manifest.get(field) for field in _NPM_DEPENDENCY_FIELDS
    )


def _lower_bound(source: str, key: str) -> bool:
    """Return whether the manifest's version key holds exactly one >= clause a specifier admits."""
    try:
        specifier = _declared_setting(tomllib.loads(source), key)
        clauses = specifier.split(",") if isinstance(specifier, str) else []
        bounds = [Specifier(part) for part in clauses if part.strip().startswith(">=")]
    except tomllib.TOMLDecodeError, InvalidSpecifier:
        return False
    return len(bounds) == 1


def editor_defaults(source: str) -> dict[str, str]:
    """Return the lowercased properties of the EditorConfig section that matches every file."""
    section = ""
    values: dict[str, str] = {}
    for raw in source.splitlines():
        line = raw.strip()
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
        elif section == "*" and "=" in line:
            key, _, value = line.partition("=")
            values[key.strip().lower()] = value.strip().lower()
    return values
