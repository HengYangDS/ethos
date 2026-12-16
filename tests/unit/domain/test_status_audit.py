"""Status audit composition tests."""

import json
from typing import TYPE_CHECKING

import pytest

import ethos.domain.status as status
from ethos.adapters.repo.git import git_files
from ethos.adapters.repo.hook.observation import hook_runtime_binding
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from tests.support.documentation import decision_fixture
from tests.support.documentation import documentation_fixture
from tests.support.documentation import mark_generated
from tests.support.documentation import over_ceiling_page
from tests.support.ethos_cli_runner import run_ethos_raw
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import commit_fixture_file
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import write_file
from tests.support.governed_repository import write_paradigm_toolchain
from tests.support.paradigm import PARADIGM_OPENSPEC_CONFIG
from tests.support.subprocesses import refusing_git

if TYPE_CHECKING:
    from pathlib import Path


def test_product_source_audit_does_not_observe_local_hook_runtime(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Source correctness is independent of local mutation-runtime activation.

    Two independent guards: the real repository's hooks are not armed, so the hook runtime
    itself reports `write_admission_not_armed:` gaps and any composition that reaches the output
    fails the prefix check; and the hook runtime's binding raises when called, so a product audit
    that observes it fails at the call, not only at the output it keeps.
    """
    repo = init_git_repo(tmp_path / "repo")
    commit_fixture_file(repo, "docs/architecture/kernel-model.md", "# Kernel model\n", "page")

    runtime_gaps = hook_runtime_binding(repo)["required_gaps"]
    assert any(gap.startswith("write_admission_not_armed:") for gap in runtime_gaps)

    def refuse(_root: Path, **_options: object) -> dict[str, object]:
        message = "the product audit must not observe the hook runtime"
        raise AssertionError(message)

    # `product_audit` may reach the name through the defining module or its own import, so both
    # are replaced; the second patch is tolerant because `status` lacks the name today.
    monkeypatch.setattr("ethos.adapters.repo.hook.observation.hook_runtime_binding", refuse)
    monkeypatch.setattr(status, "hook_runtime_binding", refuse, raising=False)

    report = status.product_audit(repo)
    gaps = report["required_gaps"]
    assert isinstance(gaps, list)
    assert not [gap for gap in gaps if str(gap).startswith("write_admission")]


def test_product_audit_forwards_the_tracked_markdown_listing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The audit hands on the Markdown pages Git lists and exactly the answers it computes."""
    repo = init_git_repo(tmp_path / "repo")
    commit_fixture_file(repo, "docs/architecture/kernel-model.md", "# Kernel model\n", "page")
    received: dict[str, object] = {}

    def record(_root: Path, **options: object) -> dict[str, object]:
        received.update(options)
        return {"verdict": "pass", "required_gaps": []}

    monkeypatch.setattr(status.repository_audit_module, "repository_audit", record)
    report = status.product_audit(repo)

    assert report == {"verdict": "pass", "required_gaps": []}
    assert received["tracked_documents"] == tuple(git_files(repo, "*.md"))
    # The forwarded set is the seam: an answer gained or lost here changes what the audit sees.
    assert set(received) == {
        "openspec_mode",
        "openspec_reporter",
        "tracked_documents",
        "openspec_shape",
        "commit_policy_observer",
        "retained_origins",
        "openspec_skills",
    }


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


def _over_length_page(repo: Path) -> str:
    """Write one registered page over the paradigm's ceiling, commit it, and name its path."""
    over_ceiling_page(repo, "docs/reference/page.md")
    commit_fixture(repo, "docs: add a long reference page")
    return "docs/reference/page.md"


def test_common_audit_keeps_the_ceiling_applied_when_the_mark_read_refuses(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A refusing mark read leaves the ceiling applied, not the whole report lost.

    The page is marked before the read refuses, so the gap below is the fallback's: a read that
    succeeded would lift it, and this test would fail.
    """
    repo = _adopter(tmp_path / "bounded-docs", registry=False)
    relative = _over_length_page(repo)
    mark_generated(repo, relative)
    commit_fixture(repo, "docs: mark the reference page generated")
    assert not [
        gap
        for gap in status.audit_for_root(repo)["docs"]["required_gaps"]
        if str(gap).startswith("docs_length_exceeded:")
    ]

    monkeypatch.setattr("ethos.adapters.repo.git_attributes.worktree_received_paths", refusing_git)
    report = status.audit_for_root(repo)
    docs = report["docs"]
    assert isinstance(docs, dict)
    gaps = docs["required_gaps"]
    assert isinstance(gaps, list)
    assert any(str(gap).startswith(f"docs_length_exceeded:{relative}:") for gap in gaps)


def test_common_audit_exempts_a_received_page_from_the_length_ceiling(tmp_path: Path) -> None:
    """The worktree's mark lifts exactly the page's length gap and adds no other."""
    repo = _adopter(tmp_path / "bounded-docs", registry=False)
    relative = _over_length_page(repo)

    unmarked_report = status.audit_for_root(repo)
    unmarked_top = unmarked_report["required_gaps"]
    assert isinstance(unmarked_top, list)
    unmarked_docs = unmarked_report["docs"]
    assert isinstance(unmarked_docs, dict)
    unmarked = unmarked_docs["required_gaps"]
    assert isinstance(unmarked, list)
    length_gap = next(
        gap for gap in unmarked if gap.startswith(f"docs_length_exceeded:{relative}:")
    )
    assert length_gap in unmarked_top

    mark_generated(repo, relative)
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


def test_a_refused_read_sends_the_audit_to_the_pages_on_disk(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The one read's "no tracked list" answer reaches the docs report as disk discovery.

    `bound_documents` answers `None` when Git names no worktree for the root or refuses the
    question, and the docs-registry provider judges the pages on disk then. This audit takes the
    same answer, so an over-length page on disk is reported here too and the two readers cannot
    disagree.

    The read is replaced on purpose: a plain directory cannot carry this composition, because the
    commit-policy observer runs first and refuses there (`git_revision_batch_invalid`, measured
    2026-12-16). The fake records its call, so a read that stops going through this name fails here
    instead of passing on the real listing, which carries the same page.
    """
    repo = _adopter(tmp_path / "unbound", registry=False)
    _over_length_page(repo)
    seen: list[Path] = []

    def answer(root: Path) -> tuple[None, frozenset[str]]:
        seen.append(root)
        return None, frozenset()

    monkeypatch.setattr(status, "bound_documents", answer)
    ceiling = load_repository_paradigm().parameter_defaults("size")["document_nonblank_lines"]

    docs = status.audit_for_root(repo)["docs"]
    assert isinstance(docs, dict)
    assert docs["required_gaps"] == [
        f"docs_length_exceeded:docs/reference/page.md:{ceiling + 1}>{ceiling}"
    ]
    assert docs["verdict"] == "block"
    assert seen == [repo]
