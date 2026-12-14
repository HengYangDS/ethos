"""Status audit composition tests."""

import json
from typing import TYPE_CHECKING

import pytest

import ethos.domain.status as status
from ethos.adapters.repo.git_attributes import worktree_received_paths
from tests.support.documentation import decision_fixture
from tests.support.documentation import documentation_fixture
from tests.support.ethos_cli_runner import run_ethos_raw
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import commit_fixture_file
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import write_paradigm_toolchain
from tests.support.paradigm import PARADIGM_OPENSPEC_CONFIG
from tests.support.subprocesses import refusing_git

if TYPE_CHECKING:
    from pathlib import Path


def test_product_audit_forwards_the_tracked_documents_to_the_repository_audit(
    monkeypatch, tmp_path: Path
) -> None:
    """The product audit hands the repository audit the tracked list and returns its report."""
    root = tmp_path / "repo"
    root.mkdir()
    profile = root / ".ethos/profile.toml"
    profile.parent.mkdir()
    profile.write_text("", encoding="utf-8")
    tracked = ["README.md", "docs/architecture/kernel-model.md"]
    received: dict[str, object] = {}

    monkeypatch.setattr(status, "git_files", lambda _root, _pattern: tracked)

    def repository_audit(_root: Path, **kwargs: object) -> dict[str, object]:
        received.update(kwargs)
        return {"verdict": "block"}

    monkeypatch.setattr(status.repository_audit_module, "repository_audit", repository_audit)

    assert status.product_audit(root) == {"verdict": "block"}
    assert received["tracked_documents"] == tuple(tracked)


def _adopter(root: Path, *, registry: bool) -> Path:
    repo = init_git_repo(root)
    write_paradigm_toolchain(repo)
    git(repo, "add", ".config/mise")
    directory = repo / ".ethos"
    directory.mkdir()
    (directory / "profile.toml").write_text(
        'profile_id = "generic-repository"\n[openspec]\nmaterial_paths = ["**"]\n'
        + ('[proof]\ngate_registry = "gates.toml"\n' if registry else ""),
        encoding="utf-8",
    )
    (repo / "openspec/specs").mkdir(parents=True)
    (repo / "openspec/config.yaml").write_text(PARADIGM_OPENSPEC_CONFIG, encoding="utf-8")
    return repo


@pytest.mark.parametrize("registry", [False, True])
@pytest.mark.parametrize("shared", [False, True])
@pytest.mark.parametrize("condition", ["valid", "derived", "role", "release", "openspec", "commit"])
def test_common_adopter_audit_is_representation_independent(
    tmp_path: Path, monkeypatch, condition: str, *, registry: bool, shared: bool
) -> None:
    """Real generic observations never inherit product layout or skip obligations."""
    repo = _adopter(tmp_path / "node", registry=registry)
    if condition in {"valid", "derived", "role", "release"}:
        source = (
            "[invalid"
            if condition == "release"
            else '[protected_refs]\nbranches = ["dev"]\n'
            if condition == "role"
            else "[protected_refs]\ntags = []\n"
            if condition == "derived"
            else '[protected_refs]\nbranches = ["dev", "main"]\n'
        )
        (repo / ".ethos/release.toml").write_text(source, encoding="utf-8")
    elif condition == "openspec":
        (repo / "openspec/config.yaml").write_text("[invalid", encoding="utf-8")
    else:
        (repo / ".ethos/workspace.toml").write_text(
            '[commit_policy]\nsubject_pattern = "["\n', encoding="utf-8"
        )
    observation = status.openspec_shape_report(repo) if shared else None
    if shared:
        monkeypatch.setattr(status, "openspec_shape_report", lambda _: pytest.fail("second read"))
    report = status.audit_for_root(repo, openspec=observation)
    valid = condition in {"valid", "derived"}
    assert report["verdict"] == ("pass" if valid else "block"), report
    docs = report["docs"]
    assert isinstance(docs, dict)
    assert docs["document_count"] == 0
    assert "schemas" not in report
    if valid:
        release = report["release_policy"]
        assert isinstance(release, dict)
        protected = release["protected_refs"]
        assert isinstance(protected, dict)
        assert protected["branches"] == ["main", "dev"]
    else:
        fragment = {
            "role": "protected_branches_policy_missing",
            "release": "release_config_invalid",
            "openspec": "openspec_config_invalid",
            "commit": "commit_policy",
        }[condition]
        gaps = report["required_gaps"]
        assert isinstance(gaps, list)
        assert any(fragment in gap for gap in gaps)


def test_common_audit_does_not_require_optional_product_capabilities(tmp_path: Path) -> None:
    """A binding-only repository has no invented release, schema or doc obligation."""
    repo = _adopter(tmp_path / "minimal", registry=False)
    (repo / ".ethos/profile.toml").write_text('profile_id = "minimal"\n', encoding="utf-8")
    report = status.audit_for_root(repo)
    assert report["verdict"] == "pass", report
    release = report["release_policy"]
    assert isinstance(release, dict)
    assert release["declaration"] == {}
    assert release["protected_refs"] == {"branches": ["main", "dev"], "tags": []}
    openspec = report["openspec"]
    assert isinstance(openspec, dict)
    assert openspec["state"] == "not_applicable"


def test_adopter_audit_reports_its_semantic_closure_beside_the_verdict(tmp_path: Path) -> None:
    """A latent closure gap is listed with its carrier and leaves the verdict unchanged."""
    repo = _adopter(tmp_path / "latent", registry=False)
    (repo / ".ethos/profile.toml").write_text('profile_id = "minimal"\n', encoding="utf-8")
    (repo / "tools").mkdir()
    (repo / "tools/check.py").write_text("import frobnicate\n", encoding="utf-8")
    git(repo, "add", "--", "tools")

    report = status.audit_for_root(repo)

    assert report["verdict"] == "pass", report
    closure = report["semantic_closure"]
    assert isinstance(closure, dict)
    gaps = closure["required_gaps"]
    assert "semantic_consumer_orphan:import:frobnicate:tools/check.py" in gaps, closure


@pytest.mark.parametrize("registry", [False, True])
def test_common_audit_enforces_the_selected_documentation_owner(
    tmp_path: Path, *, registry: bool
) -> None:
    """A native docs root retains shared identity and navigation obligations."""
    repo = _adopter(tmp_path / "native-docs", registry=registry)
    profile = repo / ".ethos/profile.toml"
    profile.write_text(profile.read_text() + '\n[roots]\ndocs = "handbook"\n')
    handbook = repo / "handbook/rulings"
    handbook.mkdir(parents=True)
    decision = handbook / "dr-0006-supply-choice.md"
    decision.write_text(decision_fixture("DR-0006", subject="sample:supply-choice"))
    report = status.audit_for_root(repo)
    assert report["verdict"] == "pass", report
    assert report["docs"]["document_count"] == 0

    git(repo, "add", "--", "handbook")
    report = status.audit_for_root(repo)
    assert report["verdict"] == "pass", report
    assert report["docs"]["document_count"] == 1

    decision.rename(handbook / "supply-choice.md")
    git(repo, "add", "--all", "--", "handbook")
    report = status.audit_for_root(repo)
    assert report["verdict"] == "block", report
    gaps = report["required_gaps"]
    assert isinstance(gaps, list)
    assert "docs_decision_name_invalid:handbook/rulings/supply-choice.md" in gaps
    docs = report["docs"]
    assert isinstance(docs, dict)
    assert docs["document_count"] == 1

    (handbook / "supply-choice.md").rename(decision)
    git(repo, "add", "--all", "--", "handbook")
    assert status.audit_for_root(repo)["verdict"] == "pass"

    (handbook / "explanation.md").write_text(
        documentation_fixture("sample:supply", "explanation", "canonical", "Supply")
    )
    git(repo, "add", "--", "handbook")
    report = status.audit_for_root(repo)
    gaps = report["required_gaps"]
    assert isinstance(gaps, list)
    assert report["verdict"] == "block", report
    assert "docs_readme_missing:handbook/rulings/README.md" in gaps
    (handbook / "README.md").write_text(
        documentation_fixture("sample:rulings", "index", "canonical", "Rulings")
        + "\nRead [the choice](dr-0006-supply-choice.md) and [explanation](explanation.md).\n"
    )
    git(repo, "add", "--", "handbook")
    assert status.audit_for_root(repo)["verdict"] == "pass"

    (handbook / "unselected.md").write_text("malformed residue\n")
    assert status.audit_for_root(repo)["verdict"] == "pass"


def test_common_audit_cannot_omit_documentation_identity(tmp_path: Path) -> None:
    """Default governance refuses a docs defect without a separately selected docs gate."""
    repo = _adopter(tmp_path / "public-docs", registry=False)
    decision = repo / "docs/rulings/choice.md"
    decision.parent.mkdir(parents=True)
    decision.write_text(documentation_fixture("sample:choice", "decision", "canonical", "Choice"))
    commit_fixture(repo, "docs: preserve a decision choice")

    observed = run_ethos_raw("prove", "--json", cwd=repo)
    report = json.loads(observed.stdout)

    assert observed.returncode != 0
    assert report["verdict"] == "block", report
    assert "docs_decision_name_invalid:docs/rulings/choice.md" in report["required_gaps"]


def _isolate_audit(monkeypatch: pytest.MonkeyPatch, captured: dict[str, object]) -> None:
    """Bind the composition to passed inputs, so only the marks' reading is under test."""

    def governance(_root: Path, **kwargs: object) -> dict[str, object]:
        captured.update(kwargs)
        return {"verdict": "pass"}

    monkeypatch.setattr(status.repository_audit_module, "governance_audit", governance)
    monkeypatch.setattr(status, "openspec_profile_enabled", lambda _root: False)
    monkeypatch.setattr(status, "tracked_paths", lambda _root: ())
    monkeypatch.setattr(status, "git_files", lambda _root, _pattern: ["big.md"])
    monkeypatch.setattr(
        status,
        "paradigm_inputs",
        lambda _root, _tracked: status.ParadigmInputs(frozenset(), None, None),
    )


def test_common_audit_reads_bound_marks_only_at_the_repository_top_level(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A nested root reads no marks through the real reader, as the gate reads none there."""
    repo = init_git_repo(tmp_path / "repo")
    commit_fixture_file(repo, ".gitattributes", "big.md linguist-generated\n", "rule")
    nested = repo / "docs"
    nested.mkdir()
    captured: dict[str, object] = {}
    _isolate_audit(monkeypatch, captured)
    # The unguarded read from below the top does mark the name, so the empty set is the guard's.
    assert worktree_received_paths(nested, ("big.md",)) == {"big.md"}
    status.audit_for_root(nested)
    assert captured["received_documents"] == frozenset()
    assert captured["tracked_documents"] == ("big.md",)


def test_common_audit_keeps_its_reports_when_the_bound_reader_refuses(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A refusing Git read leaves the ceiling applied, not the whole report lost."""
    repo = init_git_repo(tmp_path / "repo")
    captured: dict[str, object] = {}
    _isolate_audit(monkeypatch, captured)
    asked: list[tuple[str, ...]] = []

    def refusing(_root: Path, paths: tuple[str, ...]):
        asked.append(paths)
        refusing_git()

    monkeypatch.setattr("ethos.adapters.repo.git_attributes.worktree_received_paths", refusing)
    assert status.audit_for_root(repo) == {"verdict": "pass"}
    assert asked == [("big.md",)]
    assert captured["received_documents"] == frozenset()
    assert captured["tracked_documents"] == ("big.md",)


def test_common_audit_passes_the_bound_marks_of_a_top_level_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """At the top level the marks reach the audit, so a generated page keeps its exemption."""
    repo = init_git_repo(tmp_path / "repo")
    captured: dict[str, object] = {}
    _isolate_audit(monkeypatch, captured)
    marks = frozenset({"big.md"})
    monkeypatch.setattr(status, "bound_received_paths", lambda _root, _paths: marks)
    assert status.audit_for_root(repo) == {"verdict": "pass"}
    assert captured["received_documents"] == marks


def test_common_audit_exempts_a_received_page_from_the_length_ceiling(tmp_path: Path) -> None:
    """The worktree's mark lifts exactly the page's length gap and adds no other."""
    repo = _adopter(tmp_path / "bounded-docs", registry=False)
    page = repo / "docs/reference/page.md"
    page.parent.mkdir(parents=True)
    text = documentation_fixture("sample:page", "reference", "canonical", "Page")
    text += "".join(f"\nLine {number}.\n" for number in range(1001))
    page.write_text(text, encoding="utf-8")
    commit_fixture(repo, "docs: add a long reference page")

    unmarked_report = status.audit_for_root(repo)
    unmarked_top = unmarked_report["required_gaps"]
    assert isinstance(unmarked_top, list)
    unmarked_docs = unmarked_report["docs"]
    assert isinstance(unmarked_docs, dict)
    unmarked = unmarked_docs["required_gaps"]
    assert isinstance(unmarked, list)
    length_gap = next(
        gap for gap in unmarked if gap.startswith("docs_length_exceeded:docs/reference/page.md:")
    )
    assert length_gap in unmarked_top

    attributes = repo / ".gitattributes"
    attributes.write_text(
        attributes.read_text(encoding="utf-8") + "docs/reference/page.md linguist-generated\n",
        encoding="utf-8",
    )
    commit_fixture(repo, "docs: mark the reference page generated")

    marked_report = status.audit_for_root(repo)
    marked_top = marked_report["required_gaps"]
    assert isinstance(marked_top, list)
    marked_docs = marked_report["docs"]
    assert isinstance(marked_docs, dict)
    marked = marked_docs["required_gaps"]
    assert isinstance(marked, list)
    assert {gap for gap in unmarked if gap not in marked} == {length_gap}
    assert {gap for gap in marked if gap not in unmarked} == set()
    assert length_gap not in marked_top
