"""Architecture boundaries not already owned by declarative repository gates."""

import hashlib
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from ethos.adapters.openspec.cli import openspec_base_command
from ethos.adapters.openspec.cli import run_json
from ethos.adapters.repo.content.observation import observed_document_origins
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.contracts.semantic import Commitment
from ethos.repository.design.integrity import design_integrity_report
from ethos.repository.policy.surfaces import product_surface_files
from ethos.repository.registry.docs.decisions import decision_record_gaps
from ethos.repository.registry.docs.registry import build_docs_registry
from ethos.repository.registry.docs.registry import front_matter
from ethos.surface.cli.application import app
from ethos.surface.cli.catalog import register

ROOT = Path(__file__).resolve().parents[2]
DESIGN_DOCUMENTS = (
    "README.md",
    "docs/architecture/kernel-model.md",
    "docs/governance/product-design-contract.md",
    "docs/reference/command-plane.md",
    "docs/reference/glossary.md",
    "system/axioms.md",
)

AGENT_ENTRY_LINKS = (
    "docs/governance/product-design-contract.md",
    "rules/README.md",
    ".agents/skills/activation.toml",
    "openspec/",
    "docs/README.md",
)

# The writing standard is the owner's one definition, copied word for word from his shared rules
# (`rules/AGENTS.md` at 56db9f0, read 2026-11-22). The copy may be wrapped anew and never
# reworded: this is the SHA-256 of its words with every whitespace run as one space.
WRITING_STANDARD = (
    "_Fidelity, clarity, elegance (信、达、雅)_:",
    "and never change the meaning to make a sentence read better.",
    "6d8d691eb73d41ef3bfef2fbf679e0885fea1604a8674be95984b74ca5a16253",
)
# The contract's one paragraph on the standard, word for word: it keeps accessibility and
# navigation, names the standard, hands its definition to that document and keeps the contract's
# own rule on visual appeal. The owner approved this wording on 2026-11-22 (owner-words D-16).
WRITING_STANDARD_CITATION = (
    "Public prose, examples, diagrams, architecture projections, and brand assets are views of "
    "the same source meaning. They are accessible and navigable, and they answer to one standard "
    "of writing, fidelity, clarity and elegance (`信、达、雅`), which the "
    "[Writing Standard](writing-standard.md) defines. Visual appeal never permits a second "
    "ontology or an unverified completion claim."
)


def _active_change_carriers() -> tuple[Path, ...]:
    return tuple(
        path
        for path in (ROOT / "openspec/changes").iterdir()
        if path.is_dir() and path.name != "archive"
    )


def _words(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def _contract_pages() -> tuple[Path, ...]:
    """The umbrella and each page it names as an owner that says it is part of the contract."""
    umbrella = ROOT / "docs/governance/product-design-contract.md"
    part = f"part of the [Product Design Contract]({umbrella.name})"
    owners = re.findall(r"\]\(([\w-]+\.md)\) owns ", _words(umbrella))
    pages = tuple(page for name in owners if part in _words(page := umbrella.parent / name))
    assert pages, "the umbrella names no page of the contract"
    return (umbrella, *pages)


@pytest.mark.parametrize("missing", [None, *DESIGN_DOCUMENTS])
@pytest.mark.parametrize("on_disk", [False, True])
def test_design_integrity_uses_supplied_tracked_documents_as_authority(
    tmp_path, missing, *, on_disk
):
    tracked = DESIGN_DOCUMENTS
    for relative in tracked:
        destination = tmp_path / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, destination)
    rogue = tmp_path / "docs/rogue.md"
    rogue.write_text("[Owner](governance/product-design-contract.md#semantic-kernel)\n")
    if missing is not None:
        if on_disk:
            tracked = tuple(path for path in tracked if path != missing)
        else:
            (tmp_path / missing).unlink()
    report = design_integrity_report(tmp_path, tracked_documents=tracked)
    expected = (
        f"design_canonical_owner_missing:{missing}"
        if missing == "docs/governance/product-design-contract.md"
        else f"design_axioms_missing:{missing}"
        if missing == "system/axioms.md"
        else f"design_projection_missing:{missing}"
    )
    assert report["required_gaps"] == ([expected] if missing else [])
    assert report["verdict"] == ("block" if missing else "pass")
    assert isinstance(report["references"], list)
    assert "docs/rogue.md" not in report["references"]


@pytest.mark.parametrize(
    ("state", "gaps"),
    [
        ("canonical", []),
        ("active", []),
        ("archived", ["design_projection_missing:docs/architecture/kernel-model.md"]),
    ],
)
def test_a_projection_keeps_its_verdict_while_its_state_is_admitted(
    tmp_path: Path, state: str, gaps: list[str]
) -> None:
    """`active` stays admitted beside the lifecycle state; leaving both is refused.

    An archived page is no current document, so the registry does not carry it and the projection
    reads as missing rather than malformed. Both are refusals.
    """
    for relative in DESIGN_DOCUMENTS:
        destination = tmp_path / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, destination)
    projection = tmp_path / "docs/architecture/kernel-model.md"
    text = projection.read_text(encoding="utf-8")
    projection.write_text(re.sub(r"(?m)^state: \S+$", f"state: {state}", text, count=1))

    report = design_integrity_report(tmp_path, tracked_documents=DESIGN_DOCUMENTS)

    assert report["required_gaps"] == gaps
    assert report["verdict"] == ("block" if gaps else "pass")


def test_system_axioms_do_not_inherit_docs_only_comment_syntax(tmp_path: Path) -> None:
    """The title-first docs carrier cannot silently weaken axiom derivation."""
    for relative in DESIGN_DOCUMENTS:
        destination = tmp_path / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, destination)
    axiom = tmp_path / "system/axioms.md"
    metadata, delimiter, body = axiom.read_text().partition("\n---\n")
    assert delimiter
    axiom.write_text(f"<!--\n{metadata}\n---\n-->{body}")

    report = design_integrity_report(tmp_path, tracked_documents=DESIGN_DOCUMENTS)

    assert report["required_gaps"] == ["design_axioms_derivation_metadata_invalid"]


@pytest.mark.parametrize(
    ("root_entry", "gaps"),
    [
        (".claude/.cc-writes/", []),
        ("CLAUDE.md", ["design_integrity_forbidden_projection_path:CLAUDE.md"]),
    ],
)
def test_design_integrity_admits_agent_host_state_but_not_a_second_entry_point(
    tmp_path: Path, root_entry: str, gaps: list[str]
) -> None:
    """Host-local agent state is ignored content; a root CLAUDE.md would rival AGENTS.md."""
    for relative in DESIGN_DOCUMENTS:
        destination = tmp_path / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, destination)
    entry = tmp_path / root_entry
    if root_entry.endswith("/"):
        entry.mkdir(parents=True)
    else:
        entry.write_text("# A second agent entry point\n", encoding="utf-8")

    report = design_integrity_report(tmp_path, tracked_documents=DESIGN_DOCUMENTS)

    assert report["required_gaps"] == gaps
    assert report["verdict"] == ("block" if gaps else "pass")


def test_repository_ignores_agent_host_state() -> None:
    """The admitted host-local directory cannot become tracked content by accident."""
    ignored = subprocess.run(
        ["git", "check-ignore", "--quiet", ".claude/settings.local.json"], cwd=ROOT, check=False
    )
    assert ignored.returncode == 0


def test_current_change_uses_only_the_official_openspec_artifact_shape() -> None:
    changes = _active_change_carriers()

    for change in changes:
        artifacts = {
            path.relative_to(change).as_posix() for path in change.rglob("*") if path.is_file()
        }
        unsupported = {
            artifact
            for artifact in artifacts
            if artifact not in {".openspec.yaml", "proposal.md", "design.md", "tasks.md"}
            and not (artifact.startswith("specs/") and artifact.endswith(".md"))
        }
        assert not unsupported


def test_agent_entrypoint_is_thin_and_continuation_driven() -> None:
    entrypoint = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    normalized = " ".join(entrypoint.split())

    assert all(target in entrypoint for target in AGENT_ENTRY_LINKS)
    assert "ethos status --json" in entrypoint
    assert "current result" in normalized
    assert "OpenSpec" in entrypoint
    assert "Commitment is transient compilation" in entrypoint
    assert entrypoint.count("ethos status --json") == 1


def test_documentation_routes_decisions_through_one_meaningful_local_entrance() -> None:
    """The docs root routes to a real decision entrance, not a second registry."""
    root = (ROOT / "docs/README.md").read_text(encoding="utf-8")
    entrance = ROOT / "docs/decisions/README.md"
    metadata = front_matter(entrance)
    text = entrance.read_text(encoding="utf-8")

    assert "(decisions/README.md)" in root
    assert metadata["role"] == "index"
    assert "Purpose:" in text
    assert "See also:" in text
    # The decision records have one index, README.md; every other authored entry is a record.
    # Ignored and untracked host artifacts are outside the repository's authored content, so the
    # authored set is what Git reports: tracked files and new files not yet ignored.
    authored = subprocess.check_output(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "docs/decisions"],
        cwd=ROOT,
        text=True,
    ).splitlines()
    assert [path for path in authored if not Path(path).name.startswith("dr-")] == [
        "docs/decisions/README.md"
    ]


def test_decision_records_are_audited_product_surfaces() -> None:
    """Every retained Decision Record participates in product-boundary audit."""
    audited = {path.relative_to(ROOT).as_posix() for path in product_surface_files(ROOT)}
    decision_paths = sorted(
        path for path in (ROOT / "docs/decisions").glob("*.md") if path.name != "README.md"
    )
    decisions = {path.relative_to(ROOT).as_posix() for path in decision_paths}
    entrance = (ROOT / "docs/decisions/README.md").read_text(encoding="utf-8")

    assert decisions
    assert decisions <= audited
    assert "docs/decisions/README.md" in audited
    for path in decision_paths:
        assert f"({path.name})" in entrance


def test_decision_records_preserve_complete_cross_change_rationale() -> None:
    """Retained decisions consume the shared contract and keep known dates and owners."""
    registry = build_docs_registry(ROOT, retained_origins=observed_document_origins(ROOT))
    assert decision_record_gaps(ROOT, registry) == []
    for entry in registry:
        if entry.get("role") != "decision":
            continue
        path = ROOT / entry["path"]
        metadata = front_matter(path)
        text = path.read_text(encoding="utf-8")
        # The front matter is the one carrier of a record's date and status.
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(metadata["date"])), path
        assert not re.search(r"(?m)^(Status|Date):", text), path
        assert "current_owner" in metadata["relations"], path


def test_command_plane_documentation_names_every_registered_root() -> None:
    """A compressed command reference cannot call an incomplete list complete."""
    register()
    roots = {command for command in app.resolved_commands() if not command.startswith("-")}
    reference = (ROOT / "docs/reference/command-plane.md").read_text(encoding="utf-8")

    assert {root for root in roots if f"`ethos {root}" not in reference} == set()


def test_product_meaning_and_terminal_route_are_both_required_docs() -> None:
    """Repository audit keeps the two canonical semantic owners present."""
    required = load_repository_paradigm().documents.required
    assert "docs/governance/product-design-contract.md" in required
    assert "docs/plans/terminal-governance-product-design.md" in required


def test_semantic_capabilities_keep_their_existing_authority_boundaries() -> None:
    """Topology convergence does not recreate or widen semantic carriers.

    The archived lineage Change is evidence of historical design, not a current
    runtime owner.  The current kernel and official OpenSpec tree remain the
    only sources available to current planning.
    """
    assert tuple(Commitment.model_fields) == ("schema_version", "id", "acceptance")
    for relative in ("README.md", "system/axioms.md"):
        assert "Only `Attestation` persists." in (ROOT / relative).read_text(encoding="utf-8")
        assert "`Commitment` is transient" in (ROOT / relative).read_text(encoding="utf-8")

    tracked = subprocess.check_output(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT, text=True
    ).splitlines()
    assert not any(
        path.startswith("src/ethos/adapters/openspec/change_lineage/") for path in tracked
    )
    assert not any(path.startswith("src/ethos/contracts/change_lineage/") for path in tracked)
    registry = build_docs_registry(ROOT, retained_origins=observed_document_origins(ROOT))
    assert not any(entry["path"].startswith("openspec/changes/archive/") for entry in registry)
    assert not any(
        path.startswith("src/ethos/")
        and any(token in path for token in ("lineage", "hypothesis", "experiment"))
        for path in tracked
    )


def test_canonical_lane_retirement_and_lease_requirements_match_the_minimal_model() -> None:
    """Canonical requirements keep Git facts outside the four-field Lease."""
    specification = (ROOT / "openspec/specs/repository-governance/spec.md").read_text(
        encoding="utf-8"
    )
    command_plane = (ROOT / "openspec/specs/command-plane/spec.md").read_text(encoding="utf-8")

    assert [
        line
        for line in specification.splitlines()
        if line.startswith("### Requirement: Linked Work Lane retirement")
    ] == ["### Requirement: Linked Work Lane retirement has one exact effect"]

    lease_requirement = specification.split(
        "### Requirement: Lease generation identity is complete across boundaries", 1
    )[1].split("### Requirement:", 1)[0]
    for field in ("lane ref", "holder ref", "generation", "expiry"):
        assert field in lease_requirement
    for retired_field in (
        "lease ID",
        "epoch",
        "expected head",
        "raw payload SHA-256",
        "incarnation",
        "Chronicle",
    ):
        assert retired_field not in lease_requirement

    write_requirement = command_plane.split(
        "### Requirement: Work Lane writes are exact lease-generation bound", 1
    )[1].split("### Requirement:", 1)[0]
    for field in ("lane ref", "holder ref", "generation", "expiry"):
        assert field in write_requirement
    for retired_field in ("lease ID", "epoch", "expected HEAD"):
        assert retired_field not in write_requirement

    for retired_phrase in (
        "lease's `expected_head`",
        "lease/incarnation",
        "lease ID/epoch",
        "lease epoch as a string or boolean",
    ):
        assert retired_phrase not in specification


def test_canonical_specs_have_no_native_validation_issues() -> None:
    """Native success alone must not hide unresolved specification findings."""
    command = openspec_base_command()
    assert command is not None, "repository-locked OpenSpec must be provisioned"
    result = run_json(ROOT, command, ("validate", "--specs", "--strict", "--json"))
    assert result["exit_code"] == 0, result
    assert not result["parse_error"], result
    items = result["json"].get("items")
    assert isinstance(items, list)
    assert items, "canonical specification observation must not be empty"
    assert all(item.get("valid") is True for item in items), items
    findings = [(item["id"], issue) for item in items for issue in item["issues"]]
    assert findings == [], findings


def test_every_tracked_skill_is_internal_to_skills_sh_discovery() -> None:
    """skills.sh offers no ETHOS Skill, so no host install fixes a version agents did not run."""
    tracked = subprocess.run(
        ("git", "ls-files", "--", "*SKILL.md"),
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    assert tracked
    for relative in tracked:
        metadata = front_matter(ROOT / relative).get("metadata") or {}
        assert metadata.get("internal") == "true", relative


def test_the_writing_standard_is_the_one_definition_word_for_word() -> None:
    """A changed or added word in the definition's section fails; a new line wrap does not."""
    first, last, digest = WRITING_STANDARD
    standard = (ROOT / "docs/governance/writing-standard.md").read_text(encoding="utf-8")
    section = standard.split("\n## The Definition\n", 1)[1].split("\n## ", 1)[0]
    words = " ".join(section.split())
    assert " ".join(standard.split()).count(first) == 1
    assert words.startswith(first)
    assert words.endswith(last)
    assert hashlib.sha256(words.encode()).hexdigest() == digest
    pages = [page.read_text(encoding="utf-8") for page in _contract_pages()]
    assert sum(page.count("信、达、雅") for page in pages) == 1
    blocks = [block for page in pages for block in re.split(r"\n\s*\n", page)]
    [paragraph] = [block for block in blocks if "信、达、雅" in block]
    assert " ".join(paragraph.split()) == WRITING_STANDARD_CITATION
    # No other paragraph of the contract's pages names the standard, links to it or restates its
    # three terms together. A paraphrase that uses none of these names is a reader's matter.
    named = r"(?i)writing[\W_]+standard|standard\s+of\s+writing|信\W*[达達]\W*雅"
    for block in blocks:
        if block == paragraph:
            continue
        words = " ".join(block.split()).lower()
        assert not re.search(named, words), words[:80]
        assert sum(term in words for term in ("fidelity", "clarity", "elegan")) < 2, words[:80]
