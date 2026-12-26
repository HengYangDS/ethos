"""Common prose policy is enforced by the native Vale consumer."""

import sys
from typing import TYPE_CHECKING

import ethos.adapters.gates.native.inputs as native_inputs
import ethos.adapters.gates.tool as gate_tool
from ethos.adapters.toolchain.mise import native_tool_cache
from ethos.contracts.gates import load_gate_registry_declaration
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.names import authored_name_gaps
from ethos.repository.release.resources import canonical_resource
from tests.support.prose import vale

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


def test_common_vale_policy_names_conform_to_the_shared_paradigm() -> None:
    """Native policy names obey the same naming floor as other authored resources."""
    root = canonical_resource(".config/checks/vale")
    selected = frozenset(
        f".config/checks/vale/{path.relative_to(root).as_posix()}"
        for path in root.rglob("*")
        if path.is_file()
    )
    assert selected
    assert not tuple(authored_name_gaps(load_repository_paradigm(), selected))


def test_common_vale_policy_separates_machine_front_matter_from_human_prose(tmp_path: Path) -> None:
    """Machine identifiers are inert while human fields retain native diagnostics."""
    source = tmp_path / "metadata [literal].md"
    contents = (
        "---\nsubject: ethos:docs-registry\nrole: explanation\nstate: canonical\n"
        "relations: {}\nname: ethos-quality-gate-governance\n"
        "title: Quality Guide\ndescription: The report is ready.\n---\n\n"
        "# Guide\n\nUse `teh Github ethos:docs-registry` as literal code.\n"
    )
    source.write_text(contents, encoding="utf-8")
    returncode, findings = vale(tmp_path, source)
    assert returncode == 0, findings
    assert not any(findings.values())

    for correct, defective, expected in (
        (
            "description: The report is ready.",
            "description: The teh report is on Github.",
            {("Vale.Terms", "Github", 8, (35, 40))},
        ),
        (
            "title: Quality Guide",
            "title: teh Github Guide",
            {("Vale.Terms", "Github", 7, (12, 17))},
        ),
    ):
        source.write_text(contents.replace(correct, defective), encoding="utf-8")
        returncode, findings = vale(tmp_path, source)
        assert returncode == 1, findings
        assert set(findings) == {str(source)}
        assert expected <= {
            (item["Check"], item["Match"], item["Line"], tuple(item["Span"]))
            for item in findings[str(source)]
        }, findings
        assert all(item["Line"] in {7, 8} for item in findings[str(source)])


def test_common_vale_policy_reads_a_toml_title_and_never_an_entry_workaround(
    tmp_path: Path,
) -> None:
    """A known-defect entry's workaround holds commands; its title keeps every diagnostic."""
    source = tmp_path / "entry.md"
    entry = '+++\ntitle = "{title}"\nworkaround = "Run teh Github command."\n+++\n\nThe body.\n'

    source.write_text(entry.format(title="A title"), encoding="utf-8")
    accepted, clean = vale(tmp_path, source)
    source.write_text(entry.format(title="A teh Github title"), encoding="utf-8")
    rejected, findings = vale(tmp_path, source)

    assert (accepted, any(clean.values())) == (0, False), clean
    rows = findings[str(source)]
    assert rejected == 1
    assert ("Vale.Terms", "Github", 2) in {
        (item["Check"], item["Match"], item["Line"]) for item in rows
    }
    assert all(item["Line"] == 2 for item in rows)


def test_common_vale_policy_skips_only_archify_directive_lines(tmp_path: Path) -> None:
    """An Archify draft's directive lines are renderer arguments; its prose keeps the policy."""
    draft = tmp_path / "guide.archify.md"
    markdown = tmp_path / "guide.md"
    for source in (draft, markdown):
        source.write_text(
            "# Guide\n\n"
            '@source cli title="Model" path="src/ethos/cli.py" url=https://github.com/x/ethos\n'
            "@meta locale=en\n\nThe guide is published on github.\n",
            encoding="utf-8",
        )

    returncode, findings = vale(tmp_path, draft, markdown)

    assert returncode == 1, findings
    terms = {
        path: {item["Line"] for item in rows if item["Check"] == "Vale.Terms"}
        for path, rows in findings.items()
    }
    assert terms == {str(draft): {6}, str(markdown): {3, 6}}, findings


def _without_ambient_toolchain(monkeypatch: pytest.MonkeyPatch) -> None:
    """Clear PATH and bind the prepared supply cache explicitly, as hosted CI binds it."""
    project = canonical_resource("pyproject.toml").parent
    monkeypatch.setenv("ETHOS_CI_TOOL_CACHE_DIR", native_tool_cache(project).as_posix())
    monkeypatch.setenv("PATH", "")


def _quality_files(monkeypatch: pytest.MonkeyPatch, files: list[str]) -> None:
    """Stand in for Git's inventory of these inputs, none received, all classified as text."""
    monkeypatch.setattr(native_inputs, "quality_source_files", lambda *_args: files)
    monkeypatch.setattr(native_inputs, "worktree_received_paths", lambda *_args: frozenset())
    monkeypatch.setattr(native_inputs, "binary_content_paths", lambda *_args: frozenset())


def test_prose_gate_keeps_native_spelling_without_adopter_toolchain(tmp_path, monkeypatch):
    """The installed owner ignores ambient policy and preserves exact authored bytes."""
    gate = load_gate_registry_declaration().registry()["prose"]
    assert gate.providers == ("ethos.adapters.gates.tool:prose_report",)
    assert not gate.command
    document = tmp_path / "README.md"
    local = tmp_path / ".config/checks/codespell/codespell.toml"
    local.parent.mkdir(parents=True)
    local.write_text('[tool.codespell]\nignore-words-list = "teh"\n')
    (tmp_path / "pyproject.toml").write_text('[tool.codespell]\nskip = "*"\n')
    files = ["README.md", local.relative_to(tmp_path).as_posix()]
    _quality_files(monkeypatch, files)
    _without_ambient_toolchain(monkeypatch)
    for source, verdict in (
        ("The result is verified.\n", "pass"),
        ("The result is teh result.\n", "block"),
    ):
        document.write_text(source)
        report = gate_tool.prose_report(tmp_path)
        assert (report["verdict"], document.read_text()) == (verdict, source), report
        spelling = [result for result in report["native"] if result["tool"] == sys.executable]
        assert [result["command"][:6] for result in spelling] == [
            [sys.executable, "-B", "-I", "-X", "utf8", "-m"]
        ] * 2
    assert [result["exit_code"] != 0 for result in spelling] == [True, False]
    local.write_text("[tool.codespell]\nwrite-changes = true\n")
    report = gate_tool.prose_report(tmp_path)
    assert (report["verdict"], document.read_text()) == ("block", source)
    files.clear()
    report = gate_tool.prose_report(tmp_path)
    assert (report["verdict"], report["file_count"]) == ("pass", 0)


def test_prose_gate_runs_the_shipped_and_repository_vale_policy(tmp_path, monkeypatch):
    """Plain-language findings block beside spelling; each repository policy adds its own rules.

    A Vale comment control would weaken the shared floor, so the gate refuses it; code examples
    and ordinary comments stay text.
    """
    document = tmp_path / "README.md"
    local = tmp_path / ".config/checks/vale/vale.ini"
    files = ["README.md"]
    _quality_files(monkeypatch, files)
    _without_ambient_toolchain(monkeypatch)
    refused = ["native_prose_control_refused:README.md:1"]
    for source, gaps in (
        ("We use the data to decide.\n", []),
        ("```md\n<!-- vale off -->\n```\n\n<!-- Reviewed. -->\nWe use `<!-- vale off -->`.\n", []),
        ("We utilize the data to decide.\n", ["quality_gate_failed:prose-vale"]),
        ("<!-- vale off -->\nWe utilize the data to decide.\n", refused),
        ("We use the data. <!-- vale plain.concise = NO -->\n", refused),
    ):
        document.write_text(source)
        report = gate_tool.prose_report(tmp_path)
        assert (report["required_gaps"], document.read_text()) == (gaps, source), report
        assert [result["id"] for result in report["native"]] == ["prose", "prose-vale"]
    local.parent.mkdir(parents=True)
    local.write_text("[*.md]\nBasedOnStyles = Vale\nVale.Spelling = error\n")
    files.append(local.relative_to(tmp_path).as_posix())
    document.write_text("We use the qzxwvvv data to decide.\n")
    report = gate_tool.prose_report(tmp_path)
    assert [result["id"] for result in report["native"]] == [
        "prose",
        "prose-vale",
        "prose-vale-increment",
    ]
    assert report["required_gaps"] == ["quality_gate_failed:prose-vale-increment"], report
    local.write_text("[*.md]\nBasedOnStyles = Missing\n")
    report = gate_tool.prose_report(tmp_path)
    assert report["native"][-1]["required_gaps"] == [
        "quality_gate_failed:prose-vale-increment",
        "native_prose_not_read_only_clean",
    ], report


def test_prose_tools_read_a_document_named_like_an_option(tmp_path, monkeypatch):
    """A tracked name is an operand of codespell and Vale, never one of their options."""
    name = "--notes.md"
    (tmp_path / name).write_text("We utilize teh data to decide.\n")
    _quality_files(monkeypatch, [name])
    _without_ambient_toolchain(monkeypatch)
    report = gate_tool.prose_report(tmp_path)
    findings = {result["id"]: str(result["stdout"]).splitlines() for result in report["native"]}
    assert any(line.startswith(f"{name}:1:") and "teh" in line for line in findings["prose"]), (
        report
    )
    assert any(line.startswith(f"{name}:1:") for line in findings["prose-vale"]), report
