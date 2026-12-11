"""Check canonical design ownership, semantic anchors and dependent projections."""

import posixpath
import re
from typing import TYPE_CHECKING
from typing import Any

from ethos.contracts.paradigm.declaration import DesignOwner
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.contracts.verdict import close_verdict
from ethos.repository.registry.docs.registry import build_docs_registry
from ethos.repository.registry.docs.registry import front_matter

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.repository.registry.docs.registry import DocumentOrigins

ROOT_AXIOMS = "system/axioms.md"
# The one projection that carries no front matter: the repository entry document.
_ENTRY_PROJECTION = "README.md"
FORBIDDEN_ROOT_PATHS = (
    "CLAUDE.md",
    ".ethos/decomp-recipes",
    ".gitnexus",
    "docs/superpowers",
)
EXCLUDED_PARTS = frozenset(
    {"_generated", "generated", "build", "dist", "runtime", ".cache", "__pycache__"}
)
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)


def _slug(heading: str) -> str:
    """Return the CommonMark-compatible anchor grammar used by this contract."""
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", heading.lower())).strip("-")


def _anchors(text: str) -> frozenset[str]:
    return frozenset(_slug(match.group(2)) for match in HEADING_RE.finditer(text))


def _owner_links(path: Path, text: str, owner: Path) -> frozenset[str]:
    """Return structural fragment links from one document to the canonical owner."""
    return frozenset(
        fragment
        for target in LINK_RE.findall(text)
        for link, marker, fragment in (target.partition("#"),)
        if marker and link and "://" not in link and (path.parent / link).resolve() == owner
    )


def _current_carrier(relative: str, registry: dict[str, dict[str, Any]]) -> bool:
    parts = relative.split("/")
    if (
        relative.startswith("openspec/changes/archive/")
        or EXCLUDED_PARTS.intersection(parts)
        or registry.get(relative, {}).get("state") in {"archived", "superseded"}
    ):
        return False
    return (
        "/" not in relative
        or relative.startswith(
            ("docs/", "rules/", ".agents/skills/", "openspec/specs/", "openspec/changes/")
        )
        or relative in {"openspec/README.md", ROOT_AXIOMS}
    )


def _documents(
    root: Path,
    registry: dict[str, dict[str, Any]],
    tracked_documents: tuple[str, ...],
) -> dict[str, tuple[Path, str, frozenset[str]]]:
    documents: dict[str, tuple[Path, str, frozenset[str]]] = {}
    for relative in sorted(set(tracked_documents)):
        path = root / relative
        if path.is_file() and _current_carrier(relative, registry):
            text = path.read_text(encoding="utf-8")
            documents[relative] = (path, text, _anchors(text))
    return documents


def _owner_gaps(
    design: DesignOwner,
    documents: dict[str, tuple[Path, str, frozenset[str]]],
    registry: dict[str, dict[str, Any]],
) -> list[str]:
    document = documents.get(design.path)
    if document is None:
        return [f"design_canonical_owner_missing:{design.path}"]
    _, _, anchors = document
    entry = registry.get(design.path, {})
    gaps = []
    if entry.get("state") != "canonical" or "canonical_for" not in entry.get("relations", {}):
        gaps.append("design_canonical_owner_front_matter_invalid")
    gaps.extend(
        f"design_canonical_owner_anchor_missing:{anchor}"
        for anchor in sorted(frozenset(design.required_anchors) - anchors)
    )
    return gaps


def _projection_gaps(
    root: Path,
    design: DesignOwner,
    documents: dict[str, tuple[Path, str, frozenset[str]]],
    registry: dict[str, dict[str, Any]],
) -> list[str]:
    owner = (root / design.path).resolve()
    owner_target = f"{posixpath.basename(design.path)}#{design.projection_anchor}"
    gaps: list[str] = []
    for relative in design.projections:
        document = documents.get(relative)
        if document is None:
            gaps.append(f"design_projection_missing:{relative}")
            continue
        path, text, _ = document
        if design.projection_anchor not in _owner_links(path, text, owner):
            gaps.append(f"design_projection_owner_link_missing:{relative}")
        if relative != _ENTRY_PROJECTION:
            entry = registry.get(relative, {})
            relations = entry.get("relations", {})
            projection = relations.get("projects", [])
            targets = projection if isinstance(projection, list) else [projection]
            if (
                entry.get("state") != "active"
                or not any(target.endswith(owner_target) for target in targets)
                or "canonical_for" in relations
            ):
                gaps.append(f"design_projection_front_matter_invalid:{relative}")
    return gaps


def _reference_gaps(
    root: Path,
    design: DesignOwner,
    documents: dict[str, tuple[Path, str, frozenset[str]]],
) -> tuple[list[str], list[str]]:
    owner = (root / design.path).resolve()
    owned = frozenset(design.required_anchors)
    references: list[str] = []
    gaps: list[str] = []
    for relative, (path, text, _) in documents.items():
        if relative == design.path:
            continue
        links = _owner_links(path, text, owner)
        if not links:
            raw_links = frozenset(
                fragment
                for target in LINK_RE.findall(text)
                for _, marker, fragment in (target.partition("#"),)
                if marker and fragment in owned
            )
            links = raw_links
        if links:
            references.append(relative)
    return references, gaps


def _axiom_gaps(
    root: Path, design: DesignOwner, documents: dict[str, tuple[Path, str, frozenset[str]]]
) -> list[str]:
    document = documents.get(ROOT_AXIOMS)
    if document is None:
        return [f"design_axioms_missing:{ROOT_AXIOMS}"]
    path, text, _ = document
    metadata = front_matter(path)
    owner = (root / design.path).resolve()
    root_link = "root-constraint" in _owner_links(path, text, owner)
    gaps = []
    derives = posixpath.relpath(design.path, posixpath.dirname(ROOT_AXIOMS))
    if metadata.get("relations", {}).get("derives") != f"{derives}#root-constraint":
        gaps.append("design_axioms_derivation_metadata_invalid")
    if not root_link:
        gaps.append("design_axioms_root_constraint_link_missing")
    if "second semantic owner" not in text:
        gaps.append("design_axioms_derivation_boundary_missing")
    gaps.extend(
        f"design_axioms_term_missing:{term}"
        for term in ("Commitment", "Attestation", "proposition")
        if term not in text
    )
    canonical = documents.get(design.path)
    owner_text = canonical[1] if canonical is not None else ""
    verse_lines = [
        line.removeprefix("> ").strip() for line in owner_text.splitlines() if line.startswith("> ")
    ]
    if any(line in text for line in verse_lines):
        gaps.append("design_axioms_duplicates_root_verse")
    return gaps


def design_integrity_report(
    root: Path,
    *,
    tracked_documents: tuple[str, ...] | None = None,
    retained_origins: DocumentOrigins | None = None,
) -> dict[str, object]:
    """Audit design ownership, relation grammar, and derivation boundaries."""
    forbidden_paths = [path for path in FORBIDDEN_ROOT_PATHS if (root / path).exists()]
    gaps = [f"design_integrity_forbidden_projection_path:{path}" for path in forbidden_paths]
    try:
        registry = {
            entry["path"]: entry
            for entry in build_docs_registry(
                root,
                retained_origins=retained_origins,
                selected_documents=tuple(
                    relative for relative in tracked_documents if (root / relative).is_file()
                )
                if tracked_documents is not None
                else None,
            )
        }
    except ValueError as exc:
        if not str(exc).startswith(
            ("docs_metadata_invalid:", "docs_source_unavailable:", "projection_")
        ):
            raise
        return {"verdict": "block", "references": [], "required_gaps": [str(exc)]}
    documents = _documents(root, registry, tracked_documents or ())
    design = load_repository_paradigm().documents.design_owner
    references, reference_gaps = _reference_gaps(root, design, documents)
    gaps.extend(_owner_gaps(design, documents, registry))
    gaps.extend(_projection_gaps(root, design, documents, registry))
    gaps.extend(reference_gaps)
    gaps.extend(_axiom_gaps(root, design, documents))
    required_gaps = list(dict.fromkeys(gaps))
    return {
        "verdict": close_verdict("pass", required_gaps=tuple(required_gaps)),
        "references": sorted(references),
        "required_gaps": required_gaps,
    }


def front_matter_ok(path: Path) -> bool:
    """Return whether a required governance document has the ETHOS front matter."""
    if not path.exists():
        return False
    try:
        header = front_matter(path)
    except ValueError:
        return False
    return all(key in header for key in ("subject", "role", "state", "relations"))
