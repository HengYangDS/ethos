"""A refused path names an owner only when one beside this gate owns it."""

from typing import TYPE_CHECKING

from ethos.adapters.gates.formatting import prepare_source_format
from tests.support.ethos_cli_runner import lane_format
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import git
from tests.support.governed_repository import write_tree

if TYPE_CHECKING:
    from pathlib import Path


def test_official_openspec_keeps_its_metadata_and_never_formats_it(lane: Path) -> None:
    """Official OpenSpec metadata keeps its byte owner; Change Markdown belongs to Prettier."""
    tasks = "openspec/changes/fixture-change/tasks.md"
    original = (
        "# Tasks\n\n## 1. Verification\n\n"
        "- [ ] 1.1 Verify `operation-intent-*` keeps its meaning.\n"
    )
    metadata = "openspec/changes/fixture-change/.openspec.yaml"
    yaml = "schema:   spec-driven\ncreated: 2026-10-14\n"
    write_tree(lane, {tasks: original, metadata: yaml})
    head, index = git(lane, "rev-parse", "HEAD"), git(lane, "write-tree")
    selected = {item.path for item in prepare_source_format(lane)}
    assert tasks in selected
    assert metadata not in selected
    for arguments in ((), ("--check",), ("--apply", "--authorize", "--expect-head", head)):
        code, report = lane_format(lane, metadata, *arguments)
        assert (code, report["verdict"]) == (1, "block"), report
        assert report["required_gaps"] == [f"source_format_other_owner:{metadata}"], report
        assert report["data"]["format_owner"] == "official-openspec", report
        # The official carrier's checker is the OpenSpec gate; `nox -s format_check` would
        # run this gate again, which skips an `official-owner-only` path.
        assert report["next_action"] == "ethos prove --gate openspec --json"
    code, checked = lane_format(lane, tasks, "--check")
    assert (code, checked["summary"]["file_count"]) == (0, 1), checked
    assert (lane / metadata).read_text() == yaml
    assert (git(lane, "rev-parse", "HEAD"), git(lane, "write-tree")) == (head, index)


def test_a_requested_unsupported_path_names_its_declared_owner(lane: Path) -> None:
    """A path no formatter takes still has an owner; the refusal names it and its own check."""
    write_tree(lane, {"uv.lock": 'version = 1\nrevision = 3\nrequires-python = ">=3.14,<3.15"\n'})

    code, report = lane_format(lane, "uv.lock", "--check")

    assert (code, report["verdict"]) == (1, "block"), report
    assert report["required_gaps"] == ["source_format_other_owner:uv.lock"], report
    assert report["data"]["format_owner"] == "uv", report
    assert report["next_action"] == "uv lock --check", report


def test_a_requested_path_the_review_excludes_keeps_the_bare_refusal(lane: Path) -> None:
    """A vendored path this gate would format is not sent back to the command that refused it."""
    write_tree(
        lane,
        {
            ".gitattributes": "vendor/** linguist-vendored\n",
            "vendor/font/README.md": "# Font\n\ntext   \n",
        },
    )
    git(lane, "add", ".gitattributes", "vendor/font/README.md")
    commit_fixture(lane, "add vendored carrier")

    code, report = lane_format(lane, "vendor/font/README.md", "--check")

    assert (code, report["verdict"]) == (1, "block"), report
    assert report["required_gaps"] == ["source_format_other_owner:vendor/font/README.md"], report
    assert "format_owner" not in report["data"], report


def test_an_official_openspec_request_names_the_openspec_check(lane: Path) -> None:
    """The official carrier is checked by its own gate, never by the command that refused it."""
    write_tree(lane, {"openspec/config.yaml": "schema: v1\n"})
    git(lane, "add", "openspec/config.yaml")
    commit_fixture(lane, "add official record")

    code, report = lane_format(lane, "openspec/config.yaml", "--check")

    assert (code, report["verdict"]) == (1, "block"), report
    assert report["required_gaps"] == ["source_format_other_owner:openspec/config.yaml"], report
    assert report["data"]["format_owner"] == "official-openspec", report
    assert report["next_action"] == "ethos prove --gate openspec --json", report
