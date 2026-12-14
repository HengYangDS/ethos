"""Compile declared carrier formatting ownership without granting mutation authority."""

import fnmatch
import tomllib
from pathlib import Path
from typing import TYPE_CHECKING
from typing import NotRequired
from typing import TypedDict
from typing import TypeGuard
from typing import cast

from ethos.repository.policy.projections import observe_projections
from ethos.repository.release.identity import declares_running_product
from ethos.repository.release.resources import canonical_resource

if TYPE_CHECKING:
    from collections.abc import Iterable

POLICY_PATH = Path(".config/checks/format-selection/policy.toml")
# A repository increment may only declare byte-bound carriers: it forbids formatting and names
# the proof gate that verifies the bytes instead, so leaving a formatter never leaves verification.
_CARRIER_FIELDS = frozenset(
    {
        "id",
        "paths",
        "exclude_paths",
        "format_owner",
        "format_command",
        "format_check",
        "validation_owner",
        "validation_command",
        "semantic_companions",
        "mutation_policy",
    }
)
_CARRIER_PRIORITY = 100


class OwnerDeclaration(TypedDict):
    """One validated native format and quality ownership declaration."""

    id: str
    format_owner: str
    format_command: str
    format_check: str
    validation_owner: str
    validation_command: str
    mutation_policy: str
    paths: NotRequired[list[str]]
    exclude_paths: NotRequired[list[str]]
    extensions: NotRequired[list[str]]
    semantic_companions: NotRequired[list[str]]
    priority: NotRequired[int]
    projection_kind: NotRequired[str]


class CarrierAssignment(TypedDict):
    """Validated native quality owner for one tracked carrier."""

    path: str
    format_owner: str
    format_command: str
    format_check: str
    validation_owner: str
    validation_command: str
    semantic_companions: list[str]
    mutation_policy: str


class CarrierAudit(TypedDict):
    """Typed result consumed by carrier-quality checks and the CLI report."""

    schema_version: int
    kind: str
    verdict: str
    tracked_file_count: int
    assignment_count: int
    unowned_file_count: int
    multiply_owned_file_count: int
    unverified_file_count: int
    failures: list[dict[str, str]]
    assignments: list[CarrierAssignment]


def record(value: object) -> TypeGuard[dict[str, object]]:
    return isinstance(value, dict) and all(isinstance(key, str) for key in value)


def records(value: object) -> TypeGuard[list[dict[str, object]]]:
    return isinstance(value, list) and all(record(item) for item in value)


def strings(value: object) -> TypeGuard[list[str]]:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def _required_text(record: dict[str, object], field: str) -> str:
    value = record.get(field)
    if not isinstance(value, str):
        message = f"format ownership field is not text: {field}"
        raise TypeError(message)
    return value


def _ownership_declarations(value: object) -> list[OwnerDeclaration]:
    """Reject malformed native owners before selector precedence can hide one."""
    if not records(value):
        message = "format ownership declarations must be records"
        raise TypeError(message)
    for declaration in value:
        owner = _required_text(declaration, "id")
        for field in (
            "format_owner",
            "format_command",
            "format_check",
            "validation_owner",
            "validation_command",
            "mutation_policy",
        ):
            _required_text(declaration, field)
        for field in ("paths", "exclude_paths", "extensions", "semantic_companions"):
            if not strings(declaration.get(field, [])):
                message = f"format ownership selector is not a string list: {owner}:{field}"
                raise TypeError(message)
        if "projection_kind" in declaration and not _required_text(declaration, "projection_kind"):
            message = f"format ownership projection kind is empty: {owner}"
            raise ValueError(message)
        priority = declaration.get("priority", 0)
        if isinstance(priority, bool) or not isinstance(priority, int):
            message = f"format ownership priority is not an integer: {owner}"
            raise TypeError(message)
    return [cast("OwnerDeclaration", declaration) for declaration in value]


def _matches_glob(path: str, pattern: str) -> bool:
    return fnmatch.fnmatchcase(path, pattern) or Path(path).match(pattern)


def _matches_patterns(path: str, patterns: list[str]) -> bool:
    return any(_matches_glob(path, pattern) for pattern in patterns)


def _owner_matches(path: str, declaration: OwnerDeclaration) -> bool:
    suffix = Path(path).suffix.lower()
    extensions = declaration.get("extensions", [])
    has_selector = bool(declaration.get("paths")) or bool(extensions)
    selected = _matches_patterns(path, declaration.get("paths", [])) or suffix in extensions
    return (
        has_selector
        and selected
        and not _matches_patterns(path, declaration.get("exclude_paths", []))
    )


def _assignment(path: str, declaration: OwnerDeclaration) -> CarrierAssignment:
    immutable = path.startswith("openspec/changes/archive/")
    mutation_policy = "forbidden" if immutable else declaration["mutation_policy"]
    format_owner = "immutable-carrier" if immutable else declaration["format_owner"]
    format_command = "not-applicable:immutable" if immutable else declaration["format_command"]
    # An immutable carrier is checked, never rewritten, so the command that names it is its
    # owner's read-only validation rather than the formatter apply/check pair (D-4).
    format_check = declaration["validation_command"] if immutable else declaration["format_check"]
    return {
        "path": path,
        "format_owner": format_owner,
        "format_command": format_command,
        "format_check": format_check,
        "validation_owner": declaration["validation_owner"],
        "validation_command": declaration["validation_command"],
        "semantic_companions": declaration.get("semantic_companions", []),
        "mutation_policy": mutation_policy,
    }


def declared_paths(
    paths: Iterable[str], declarations: Iterable[OwnerDeclaration]
) -> frozenset[str]:
    """Return the paths that any of the declarations selects."""
    selected = tuple(declarations)
    return frozenset(path for path in paths if any(_owner_matches(path, item) for item in selected))


def governing_root(root: Path) -> Path:
    """Name the root whose format policy judges a repository under any runtime.

    A tree whose manifest names the running product and that holds its own policy is judged by
    that policy; any other repository by the shipped one, beside which its own file is only an
    increment of byte-bound carriers. As for the gate policy, a link or a file that resolves
    outside the tree never makes it the product.
    """
    manifest = root / "pyproject.toml"
    try:
        own = (
            _regular_inside(root, root / POLICY_PATH)
            and _regular_inside(root, manifest)
            and declares_running_product(manifest.read_bytes())
        )
    except OSError:
        own = False
    return root if own else canonical_resource()


def governing_policy(root: Path) -> Path:
    """Select the format policy file of the repository's governing root."""
    return governing_root(root) / POLICY_PATH


def _regular_inside(root: Path, path: Path) -> bool:
    try:
        resolved = path.resolve(strict=True)
    except OSError, RuntimeError:
        return False
    return not path.is_symlink() and resolved.is_relative_to(root.resolve()) and resolved.is_file()


def repository_carriers(root: Path, *, gate_ids: frozenset[str]) -> list[OwnerDeclaration]:
    """Read a repository's byte-bound carriers, each verified by one of its proof gates."""
    path = root / POLICY_PATH
    invalid = f"format_selection_increment_invalid:{POLICY_PATH.as_posix()}"
    if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(invalid)
    try:
        config = tomllib.loads(path.read_text(encoding="utf-8"))
        declarations = _ownership_declarations(config.get("ownership", []))
    except (UnicodeError, tomllib.TOMLDecodeError, TypeError, ValueError) as error:
        raise ValueError(invalid) from error
    if set(config) - {"ownership"}:
        raise ValueError(invalid)
    for declaration in declarations:
        if (
            set(declaration) - _CARRIER_FIELDS
            or declaration["format_owner"] != "immutable-carrier"
            or declaration["mutation_policy"] != "forbidden"
            or not declaration.get("paths")
            or declaration["validation_owner"] not in gate_ids
        ):
            message = f"format_selection_increment_invalid:{declaration['id']}"
            raise ValueError(message)
    return [{**declaration, "priority": _CARRIER_PRIORITY} for declaration in declarations]


def canonical_text_paths(paths: tuple[str, ...], configuration: Path) -> frozenset[str]:
    """Name the paths that a `canonical-text` ownership row of the policy owns."""
    config = tomllib.loads(configuration.read_text(encoding="utf-8"))
    rows = [
        item
        for item in _ownership_declarations(config.get("ownership"))
        if item.get("mutation_policy") == "canonical-text"
    ]
    return frozenset(path for path in paths if any(_owner_matches(path, row) for row in rows))


def audit(
    root: Path,
    *,
    paths: tuple[str, ...],
    configuration: Path | None = None,
    carriers: tuple[OwnerDeclaration, ...] = (),
) -> CarrierAudit:
    """Compile effective quality ownership for tracked or explicitly selected carriers."""
    config = tomllib.loads((configuration or root / POLICY_PATH).read_text(encoding="utf-8"))
    declarations = [*_ownership_declarations(config.get("ownership")), *carriers]
    projection_kinds = (
        {item.output: item.kind for item in observe_projections(root)}
        if any("projection_kind" in item for item in declarations)
        else {}
    )
    tracked = paths
    assignments: list[CarrierAssignment] = []
    failures: list[dict[str, str]] = []
    unowned = multiply_owned = unverified = 0
    for path in tracked:
        matches = [
            item
            for item in declarations
            if _owner_matches(path, item)
            and (
                "projection_kind" not in item
                or projection_kinds.get(path) == item["projection_kind"]
            )
        ]
        if not matches:
            unowned += 1
            failures.append({"path": path, "reason": "tracked carrier has no quality owner"})
            continue
        priority = max((item.get("priority", 0) for item in matches), default=0)
        primary = [item for item in matches if item.get("priority", 0) == priority]
        if len(primary) != 1:
            multiply_owned += 1
            owners = ",".join(str(item.get("id", "")) for item in primary)
            failures.append({"path": path, "reason": f"multiple primary quality owners: {owners}"})
            continue
        assignment = _assignment(path, primary[0])
        required = (
            "format_owner",
            "format_command",
            "format_check",
            "validation_owner",
            "validation_command",
            "mutation_policy",
        )
        if not all(assignment[field] for field in required):
            unverified += 1
            failures.append({"path": path, "reason": "quality ownership is incomplete"})
            continue
        assignments.append(assignment)
    return {
        "schema_version": 1,
        "kind": "ethos_format_selection_audit",
        "verdict": "block" if failures else "pass",
        "tracked_file_count": len(tracked),
        "assignment_count": len(assignments),
        "unowned_file_count": unowned,
        "multiply_owned_file_count": multiply_owned,
        "unverified_file_count": unverified,
        "failures": failures,
        "assignments": assignments,
    }
