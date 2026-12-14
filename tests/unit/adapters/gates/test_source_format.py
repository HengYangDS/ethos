"""Public source formatting preserves exact inputs, native ignores and write admission."""

import json
from typing import TYPE_CHECKING
from typing import Any
from unittest.mock import Mock

import pytest

import ethos.adapters.gates.formatting as formatting_gate
import ethos.adapters.gates.tool as gate_tool
import ethos.adapters.mutation.source_format as mutation
from ethos.adapters.gates.configuration import configuration_report
from ethos.adapters.gates.formatting import prepare_source_format
from ethos.adapters.gates.native.inputs import authored_text_files
from ethos.adapters.gates.native.inputs import authored_text_gaps
from ethos.adapters.gates.native.inputs import paradigm_received_paths
from ethos.repository.profile import ProofPolicy
from ethos.repository.profile import SourceContract
from tests.support.ethos_cli_runner import run_ethos_raw
from tests.support.governed_repository import BASE_MARKDOWN
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import write_test_profile
from tests.support.governed_repository import write_tree

if TYPE_CHECKING:
    from pathlib import Path


def _command(root: Path, *arguments: str) -> tuple[int, dict[str, Any]]:
    completed = run_ethos_raw("lane", "format", *arguments, "--root", str(root), "--json", cwd=root)
    assert completed.stdout.startswith("{"), completed.stderr
    return completed.returncode, json.loads(completed.stdout)


def test_public_native_fix_and_check_share_literal_inputs(lane: Path) -> None:
    sources = {
        "src/product.py": "value=1\n",
        "src/ignored.py": "ignored=2\n",
        "docs/with space.md": "# Exact\n\ntext   \n\n- item\n\n  ```text\n  value\n  ```\n",
        "docs/[literal]*.md": "# Literal\n\ntext   \n",
        "docs/new.md": "# New\n\ntext   \n",
        "source.json": '{"value":true}\n',
        "source.yaml": "value: [ one,two ]\n",
        "source.toml": "value=[1,2]\n",
        "src/native.mjs": "export const value={valid:true};\n",
        "tools/native.sh": "if true;then echo native;fi\n",
        "assets/native.svg": (
            '<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1">'
            '<path d="M0 0h1v1H0z"/></svg>\n'
        ),
    }
    preserved = {
        "docs/untouched.md": "# Ignored\n\ntext   \n",
        "openspec/changes/archive/old/spec.md": "# Captured\n\ntext   \n",
        "package-lock.json": '{"producer":[1,2]}\n',
    }
    write_tree(
        lane,
        {
            **sources,
            **preserved,
            ".gitignore": "src/ignored.py\n",
            ".config/checks/prettier/prettierignore": "../../../docs/untouched.md\n",
        },
    )
    (lane / "src/product.py").chmod(0o755)
    (lane / "docs/new.md").chmod(0o640)
    git(lane, "add", "-f", "src/ignored.py")
    head, index = git(lane, "rev-parse", "HEAD"), git(lane, "write-tree")
    paths = tuple(sources)
    code, preview = _command(lane, *paths)
    assert (code, preview["verdict"], preview["state"]) == (0, "pass", "ready")
    assert set(preview["data"]["files"]) == set(preview["data"]["changed_paths"]) == set(paths)
    assert all((lane / path).read_text() == content for path, content in sources.items())

    code, refused = _command(lane, *paths, "--check")
    assert (code, refused["verdict"]) == (1, "block")
    code, applied = _command(lane, *paths, "--apply", "--authorize", "--expect-head", head)
    assert (code, applied["verdict"], applied["state"]) == (0, "pass", "formatted"), applied
    assert (lane / "src/product.py").read_text() == "value = 1\n"
    assert (lane / "src/ignored.py").read_text() == "ignored = 2\n"
    assert (lane / "source.json").read_text() == '{ "value": true }\n'
    assert (lane / "source.yaml").read_text() == "value: [one, two]\n"
    assert (lane / "src/product.py").stat().st_mode & 0o777 == 0o755
    assert (lane / "docs/new.md").stat().st_mode & 0o777 == 0o640
    accepted = {path: (lane / path).read_bytes() for path in paths}
    code, checked = _command(lane, *paths, "--check")
    assert (code, checked["verdict"], checked["next_action"]) == (0, "pass", ""), checked
    code, repeated = _command(lane, *paths, "--apply", "--authorize", "--expect-head", head)
    assert (code, repeated["verdict"], repeated["data"]["changed_paths"]) == (0, "pass", [])
    assert all((lane / path).read_bytes() == content for path, content in accepted.items())
    assert all((lane / path).read_text() == content for path, content in preserved.items())
    assert (git(lane, "rev-parse", "HEAD"), git(lane, "write-tree")) == (head, index)

    code, inventory = _command(lane)
    assert (code, inventory["verdict"]) == (0, "pass"), inventory
    files = set(inventory["data"]["files"])
    assert {"src/ignored.py", "docs/new.md"} <= files
    assert not {"openspec/changes/archive/old/spec.md", "package-lock.json"} & files
    assert inventory["data"]["ignored_paths"] == ["docs/untouched.md"]


def test_native_markdown_and_formatting_share_declared_authored_inputs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Both share authored inputs and resolve Node, which reads Git state, once per operation."""
    root = init_git_repo(tmp_path / "repo")
    preserved = {
        "docs/upstream.md": "# Upstream\n\ntext   \n",
        "docs/generated.md": "# Generated\n\ntext   \n",
        "docs/projected.md": "# Projection\n\ntext   \n",
        "docs/archive/captured.md": "# Captured\n\ntext   \n",
    }
    write_tree(
        root,
        {
            **preserved,
            "docs/current.md": "# Current\n\nWords.\n",
            "package-lock.json": "{}\n",
            ".config/checks/ci-projection/policy.toml": (
                'schema = "ethos-ci-template-consistency-v1"\n'
                '[[projection]]\ntemplate = "docs/current.md"\n'
                'projection = "docs/projected.md"\nkind = "copy"\n'
            ),
        },
    )
    upstream = "package-lock.json#packages/node_modules/example"
    producer = ".config/checks/ci-projection/policy.toml"
    write_test_profile(
        root,
        proof=ProofPolicy(
            source_contracts=(
                SourceContract(
                    kind="upstream",
                    input_refs=(upstream,),
                    members={"docs/upstream.md": (upstream, "package/README.md")},
                    integrity_gate="upstream-integrity",
                ),
                SourceContract(
                    kind="generated",
                    input_refs=(producer,),
                    members={"docs/generated.md": (producer, "docs/generated.md")},
                    integrity_gate="generated-integrity",
                ),
            )
        ),
    )
    expected = {*BASE_MARKDOWN, "docs/current.md"}
    resolve = Mock(wraps=formatting_gate.resolve_node_runtime)
    monkeypatch.setattr(formatting_gate, "resolve_node_runtime", resolve)
    formatted = {item.path for item in prepare_source_format(root) if item.path.endswith(".md")}
    report = gate_tool.markdown_lint_report(root)
    assert (formatted, resolve.call_count) == (expected, 1)
    assert set(report["native"][0]["files"]) == expected, report
    assert report["native"][0]["verdict"] == "pass", report
    assert all((root / path).read_text() == content for path, content in preserved.items())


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
        code, report = _command(lane, metadata, *arguments)
        assert (code, report["verdict"]) == (1, "block"), report
        assert report["required_gaps"] == [f"source_format_other_owner:{metadata}"], report
        assert report["data"]["format_owner"] == "official-openspec", report
        assert report["next_action"] == "uv run --frozen --offline python -m nox -s format_check"
    code, checked = _command(lane, tasks, "--check")
    assert (code, checked["summary"]["file_count"]) == (0, 1), checked
    assert (lane / metadata).read_text() == yaml
    assert (git(lane, "rev-parse", "HEAD"), git(lane, "write-tree")) == (head, index)


def test_a_requested_unsupported_path_names_its_declared_owner(lane: Path) -> None:
    """A path no formatter takes still has an owner; the refusal names it and its own check."""
    write_tree(lane, {"uv.lock": 'version = 1\nrevision = 3\nrequires-python = ">=3.14,<3.15"\n'})

    code, report = _command(lane, "uv.lock", "--check")

    assert (code, report["verdict"]) == (1, "block"), report
    assert report["required_gaps"] == ["source_format_other_owner:uv.lock"], report
    assert report["data"]["format_owner"] == "uv", report
    assert report["next_action"] == "uv lock --check", report


_CARRIERS = ".config/checks/format-selection/policy.toml"
_RECEIVED = ("linguist-vendored", "linguist-generated")
_DECLARATION = "format_selection_increment_invalid:custody-bound-sources"
_INCREMENT = f"format_selection_increment_invalid:{_CARRIERS}"
_CARRIER = (
    '[[ownership]]\nid = "custody-bound-sources"\npaths = ["content/**", "assets/**"]\n'
    'format_owner = "immutable-carrier"\nformat_command = "not-applicable:custody-bound"\n'
    'format_check = "verify"\nvalidation_owner = "openspec-baseline"\n'
    'validation_command = "verify"\nmutation_policy = "forbidden"\n'
)


def test_repository_immutable_carriers_keep_their_bytes_for_every_formatter(lane: Path) -> None:
    """Byte-bound carriers leave every formatter, yet every read-only check still reads them."""
    bound = {"content/data.json": '{"value":true}\n', "content/notes.md": "# B\n\nteh   \n"}
    bound["assets/a.svg"] = '<svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0h1v1z"/></svg>\n'
    write_tree(lane, {**bound, "docs/new.md": "# New\n\ntext   \n", _CARRIERS: _CARRIER})
    head, index = git(lane, "rev-parse", "HEAD"), git(lane, "write-tree")

    selected = {item.path for item in prepare_source_format(lane)}
    assert (selected & {*bound, "docs/new.md"}) == {"docs/new.md"}
    linted, prose = gate_tool.markdown_lint_report(lane), gate_tool.prose_report(lane)
    assert "content/notes.md" not in linted["native"][0]["files"]
    assert "content/notes.md" in json.dumps(linted["native"][1:]), linted
    assert (prose["verdict"], "content/notes.md" in json.dumps(prose)) == ("block", True), prose
    assert configuration_report(lane)["required_gaps"] == []
    code, refused = _command(lane, "content/data.json", "--check")
    assert (code, "source_format_other_owner" in json.dumps(refused)) == (1, True), refused
    code, applied = _command(lane, "--apply", "--authorize", "--expect-head", head)
    assert (code, applied["data"]["changed_paths"]) == (0, ["docs/new.md"]), applied
    assert all((lane / path).read_text() == content for path, content in bound.items())
    assert (git(lane, "rev-parse", "HEAD"), git(lane, "write-tree")) == (head, index)


def test_received_paths_leave_every_authored_selection(lane: Path) -> None:
    """No authored check selects vendored bytes or rewrites them; a named one has another owner.

    A drift refusal names the apply and the two attributes that mark a path received.
    """
    kept = {
        ".gitattributes": "vendor/** linguist-vendored\n* text=auto eol=lf\n",
        "vendor/font/LICENSE": "Grant\n\n\nTerms\n",
        "vendor/font/README.md": "# Font\n\n\nteh   \n",
        "vendor/font/meta.json": '{"a":[1,2]}\n',
    }
    write_tree(lane, {**kept, "docs/new.md": "# New\n\ntext   \n"})
    head, drift = git(lane, "rev-parse", "HEAD"), ["source_format_drift:docs/new.md"]
    reports = (
        formatting_gate.source_format_report,
        gate_tool.markdown_lint_report,
        gate_tool.prose_report,
        configuration_report,
    )

    assert [report(lane)["required_gaps"] for report in reports] == [drift, drift, [], []]
    checked = _command(lane, "--check")[1]
    assert checked["required_gaps"] == drift
    assert all(name in checked["next_action"] for name in ("--apply", *_RECEIVED)), checked
    named = _command(lane, "vendor/font/LICENSE", "--check")[1]["required_gaps"]
    assert named == ["source_format_other_owner:vendor/font/LICENSE"]
    outside = _command(lane, "../outside.md", "--check")[1]["required_gaps"]
    assert outside == ["source_format_path_invalid:../outside.md"]
    code, applied = _command(lane, "--apply", "--authorize", "--expect-head", head)
    assert (code, applied["data"]["changed_paths"]) == (0, ["docs/new.md"]), applied
    assert all((lane / path).read_text() == content for path, content in kept.items())


@pytest.mark.parametrize(
    ("policy", "frozen"),
    [(_CARRIER, {"content/data.json"}), (_CARRIER.replace("openspec-baseline", "none"), set())],
    ids=["verified", "unverified"],
)
def test_only_verified_byte_bound_carriers_are_received(
    lane: Path, policy: str, frozen: set
) -> None:
    """Besides Git's vendored and generated paths, the paradigm receives verified carriers only."""
    files = {"content/data.json": "{}\n", "docs/new.md": "# New\n", "web/app.js": "var v;\n"}
    write_tree(
        lane, {**files, _CARRIERS: policy, ".gitattributes": "web/app.js linguist-generated\n"}
    )

    assert paradigm_received_paths(lane, tuple(files)) == {"web/app.js", *frozen}


@pytest.mark.parametrize(
    ("attributes", "content", "gaps"),
    [
        ("", b"# Notes\n", []),
        ("docs/notes.md -text\n", b"# Notes\n", []),
        ("", b"# Notes\0\n", ["authored_text_binary:docs/notes.md"]),
        ("", b"# Notes\n" + b"text " * 2000 + b"\0\n", ["authored_text_binary:docs/notes.md"]),
        ("", b"# Notes\xff\n", ["authored_text_encoding:docs/notes.md"]),
        ("docs/notes.md -text\n", b"# Notes\0\n", ["authored_text_binary:docs/notes.md"]),
    ],
    ids=["text", "byte-exact-text", "nul", "late-nul", "utf8", "byte-exact-nul"],
)
def test_authored_text_is_judged_by_git_content_classification(
    lane: Path, attributes: str, content: bytes, gaps: list[str]
) -> None:
    """One judgement of Git's content classification serves every consumer; -text decides none."""
    with (lane / ".gitattributes").open("a", encoding="utf-8") as declared:
        declared.write(attributes)
    (lane / "docs").mkdir(exist_ok=True)
    (lane / "docs/notes.md").write_bytes(content)
    head = git(lane, "rev-parse", "HEAD")

    reports = (
        formatting_gate.source_format_report(lane),
        gate_tool.markdown_lint_report(lane),
        gate_tool.prose_report(lane),
    )
    code, applied = _command(lane, "--apply", "--authorize", "--expect-head", head)

    for report in reports:
        judged = ("authored_text", "source_format_not_text")
        assert [gap for gap in report["required_gaps"] if gap.startswith(judged)] == gaps, report
    assert (
        code,
        bool([gap for gap in applied["required_gaps"] if gap.startswith("authored_text")]),
    ) == (int(bool(gaps)), bool(gaps))
    assert (lane / "docs/notes.md").read_bytes() == content


@pytest.mark.parametrize(
    ("policy", "gap"),
    [
        (_CARRIER.replace('"immutable-carrier"', '"prettier"'), _DECLARATION),
        (_CARRIER.replace('"forbidden"', '"native-formatter"'), _DECLARATION),
        (_CARRIER + 'extensions = [".json"]\n', _DECLARATION),
        (_CARRIER + "priority = 200\n", _DECLARATION),
        (_CARRIER.replace('["content/**", "assets/**"]', "[]"), _DECLARATION),
        (_CARRIER.replace("openspec-baseline", "unproven-verifier"), _DECLARATION),
        (_CARRIER.replace("content/**", "openspec/specs/**"), "multiple primary quality owners"),
        (_CARRIER + "[policy]\nline_width = 80\n", _INCREMENT),
        ("[[ownership]\n", _INCREMENT),
        (None, _INCREMENT),
    ],
)
def test_repository_carriers_cannot_take_or_weaken_product_ownership(
    lane: Path, policy: str | None, gap: str
) -> None:
    """An increment is one owned table that only forbids formatting under a proven verifier."""
    sources = {"content/data.json": '{"value":true}\n', "openspec/specs/live/a.md": "# Live\n"}
    target = "carriers.toml" if policy is None else _CARRIERS
    write_tree(lane, {**sources, target: policy or _CARRIER})
    if policy is None:
        (lane / _CARRIERS).parent.mkdir(parents=True, exist_ok=True)
        (lane / _CARRIERS).symlink_to(lane / target)
    code, refused = _command(lane, *sources, "--check")
    assert (code, gap in json.dumps(refused)) == (1, True), refused
    assert all((lane / path).read_text() == content for path, content in sources.items())


@pytest.mark.parametrize(
    "arguments", [("--apply",), ("--apply", "--authorize", "--expect-head", "0" * 40)]
)
def test_public_fix_refuses_missing_or_stale_authority_without_writes(
    lane: Path, arguments: tuple[str, ...]
) -> None:
    relative, original = "src/product.py", "value=1\n"
    write_tree(lane, {relative: original})
    (lane / relative).chmod(0o640)
    code, result = _command(lane, relative, *arguments)
    assert (code, result["verdict"]) == (1, "block"), result
    assert (lane / relative).read_text() == original
    assert (lane / relative).stat().st_mode & 0o777 == 0o640


def test_native_parse_refusal_preserves_every_selected_file(lane: Path) -> None:
    sources = {"src/product.py": "value=1\n", "source.json": "{ broken }\n"}
    write_tree(lane, sources)
    code, result = _command(
        lane, *sources, "--apply", "--authorize", "--expect-head", git(lane, "rev-parse", "HEAD")
    )
    assert (code, result["verdict"]) == (1, "block"), result
    assert all((lane / path).read_text() == content for path, content in sources.items())


def test_native_policy_warning_refuses_postimages_and_preserves_original_diagnostics(
    lane: Path,
) -> None:
    sources = {"src/product.py": "value=1\n", "source.json": '{"value":true}\n'}
    write_tree(lane, {**sources, ".config/checks/prettier/prettier.toml": "unknownFormat = true\n"})
    code, result = _command(
        lane, *sources, "--apply", "--authorize", "--expect-head", git(lane, "rev-parse", "HEAD")
    )
    assert (code, result["verdict"]) == (1, "block"), result
    assert all((lane / path).read_text() == content for path, content in sources.items())
    native = result["data"]["errors"][0]
    assert native["exit_code"] == 0
    assert "unknownFormat" in native["stderr"]


def test_native_ignore_and_literal_pragma_preserve_original_bytes(lane: Path) -> None:
    sources = {
        "docs/untouched.md": "# Ignored\n\ntext   \n",
        "docs/example.md": "# Native\n\n<!-- prettier-ignore -->\n|a|b|\n|-|-|\n|1|2|\n",
    }
    write_tree(
        lane, {**sources, ".config/checks/prettier/prettierignore": "../../../docs/untouched.md\n"}
    )
    code, result = _command(lane, *sources, "--check")
    assert (code, result["verdict"]) == (0, "pass"), result
    assert result["data"]["ignored_paths"] == ["docs/untouched.md"]
    assert all((lane / path).read_text() == content for path, content in sources.items())


def test_ignore_file_outside_its_carrier_is_refused_without_writes(lane: Path) -> None:
    sources = {"docs/untouched.md": "# Ignored\n\ntext   \n"}
    write_tree(lane, {**sources, ".prettierignore": "docs/untouched.md\n"})
    code, result = _command(lane, *sources, "--check")
    assert (code, result["verdict"]) == (1, "block"), result
    assert "native_tool_configuration_location_invalid:prettier-ignore" in json.dumps(result)
    assert all((lane / path).read_text() == content for path, content in sources.items())


def test_protected_root_cannot_fix_authored_source(lane: Path) -> None:
    root = lane.parent / "repo"
    relative, original = "source.json", '{"value":true}\n'
    write_tree(root, {relative: original})
    code, result = _command(
        root, relative, "--apply", "--authorize", "--expect-head", git(root, "rev-parse", "HEAD")
    )
    assert (code, result["verdict"]) == (1, "block"), result
    assert (root / relative).read_text() == original


def test_literal_input_without_final_newline_is_fixed_idempotently(lane: Path) -> None:
    relative = 'src/native "quote" \\ path.py'
    write_tree(lane, {relative: "value=1"})
    head = git(lane, "rev-parse", "HEAD")
    code, applied = _command(lane, relative, "--apply", "--authorize", "--expect-head", head)
    assert (code, applied["verdict"]) == (0, "pass"), applied
    assert (lane / relative).read_bytes() == b"value = 1\n"
    code, checked = _command(lane, relative, "--check")
    assert (code, checked["verdict"]) == (0, "pass"), checked


def test_missing_required_input_remains_unknown_without_mutation(lane: Path) -> None:
    write_tree(lane, {"src/valid.py": "value=1\n"})
    code, result = _command(
        lane,
        "src/valid.py",
        "src/missing.py",
        "--apply",
        "--authorize",
        "--expect-head",
        git(lane, "rev-parse", "HEAD"),
    )
    assert (code, result["verdict"]) == (1, "unknown"), result
    assert (lane / "src/valid.py").read_bytes() == b"value=1\n"


@pytest.mark.parametrize("relative", ["../outside.py", "src/linked.py"])
def test_escaping_or_linked_input_is_refused_before_any_write(lane: Path, relative: str) -> None:
    write_tree(lane, {"src/valid.py": "value=1\n"})
    outside = lane.parent / "outside.py"
    outside.write_text("outside=1\n")
    if relative == "src/linked.py":
        (lane / relative).symlink_to(outside)
    code, result = _command(lane, "src/valid.py", relative, "--check")
    assert (code, result["verdict"]) == (1, "block"), result
    assert (lane / "src/valid.py").read_text() == "value=1\n"
    assert outside.read_text() == "outside=1\n"


@pytest.mark.parametrize("relative", ["LICENSE", "linked/notes.txt", "missing.txt"])
def test_authored_text_refuses_missing_or_linked_inputs(tmp_path: Path, relative: str) -> None:
    """Broad selection retains unavailable inputs for the native reader to refuse."""
    root = init_git_repo(tmp_path / "repo")
    original = root / "original"
    original.mkdir()
    content = original / "notes.txt"
    content.write_bytes(b"Preserved original.\n")
    if relative == "LICENSE":
        (root / relative).symlink_to(content)
    elif relative == "linked/notes.txt":
        (root / "linked").symlink_to(original, target_is_directory=True)
    selected = authored_text_files(root, (relative,))
    assert selected == (relative,)
    assert authored_text_gaps(root, selected) == [f"authored_text_path_invalid:{relative}"]
    assert content.read_bytes() == b"Preserved original.\n"


def _refused_without_writes(lane: Path, mode: str, files: dict[str, str], *selected: str) -> None:
    """Run the public check or fix of a conflicting increment; no byte or index entry may change."""
    write_tree(lane, files)
    index = git(lane, "write-tree")
    fix = ("--apply", "--authorize", "--expect-head", git(lane, "rev-parse", "HEAD"))
    code, result = _command(lane, *selected, *(fix if mode == "fix" else ("--check",)))
    assert (code, result["verdict"]) == (1, "block"), result
    assert "native_formatter_policy_conflict" in str(result["required_gaps"])
    assert all((lane / path).read_text() == content for path, content in files.items())
    assert git(lane, "write-tree") == index


@pytest.mark.parametrize("mode", ["check", "fix"])
def test_conflicting_native_increment_refuses_all_postimages(lane: Path, mode: str) -> None:
    sources = {
        "source.json": '{"nested":{"value":"' + "x" * 100 + '"}}\n',
        "src/valid.py": "value=1\n",
    }
    increment = {".config/checks/prettier/prettier.toml": "tabWidth = 4\n"}
    _refused_without_writes(lane, mode, {**sources, **increment}, *sources)


@pytest.mark.parametrize("mode", ["check", "fix"])
def test_conflicting_python_formatter_increment_cannot_replace_shared_policy(
    lane: Path, mode: str
) -> None:
    files = {
        "src/valid.py": 'value = {"native": "' + "x" * 90 + '"}\n',
        ".config/checks/ruff/ruff.toml": "line-length = 200\n",
    }
    _refused_without_writes(lane, mode, files, "src/valid.py")


@pytest.mark.parametrize("changed", ["source", "index"])
def test_source_or_index_drift_blocks_the_native_fix(
    lane: Path, monkeypatch: pytest.MonkeyPatch, changed: str
) -> None:
    sources = {"src/first.py": "first=1\n", "src/second.py": "second=2\n"}
    write_tree(lane, sources)
    native = mutation.prewrite_guard

    def drift(**arguments):
        decision = native(**arguments)
        if changed == "source":
            (lane / "src/first.py").write_text("peer=3\n")
        else:
            git(lane, "add", "src/first.py")
        return decision

    monkeypatch.setattr(mutation, "prewrite_guard", drift)
    code, result = _command(
        lane, *sources, "--apply", "--authorize", "--expect-head", git(lane, "rev-parse", "HEAD")
    )
    assert (code, result["verdict"]) == (1, "block"), result
    assert (lane / "src/first.py").read_text() == (
        "peer=3\n" if changed == "source" else sources["src/first.py"]
    )
    assert (lane / "src/second.py").read_text() == sources["src/second.py"]


@pytest.mark.parametrize(
    ("relative", "content", "gap"),
    [
        ("notes.txt", b"plain\xff\n", "authored_text_encoding:notes.txt"),
        ("VERSION", b"1.0.0\xff\n", "authored_text_encoding:VERSION"),
        (
            ".config/checks/native/native.ini",
            b"name=ok\0\n",
            "authored_text_binary:.config/checks/native/native.ini",
        ),
        (
            ".config/checks/vale/styles/config/vocabularies/project/accept.txt",
            b"word\xff\n",
            "authored_text_encoding:.config/checks/vale/styles/config/vocabularies/project/accept.txt",
        ),
    ],
    ids=["plain-text", "extensionless", "ini-nul", "vocabulary"],
)
def test_source_format_judges_authored_bytes_before_formatter_selection(
    lane: Path, relative: str, content: bytes, gap: str
) -> None:
    """Unformatted authored carriers refuse malformed bytes before any source can be changed."""
    target = lane / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    (lane / "src").mkdir(exist_ok=True)
    source = lane / "src/product.py"
    source.write_bytes(b"value=1\n")
    before = {path: path.read_bytes() for path in (target, source)}
    head, index = git(lane, "rev-parse", "HEAD"), git(lane, "write-tree")
    report = formatting_gate.source_format_report(lane)
    assert (report["verdict"], report["required_gaps"]) == ("block", [gap]), report
    code, applied = _command(lane, "--apply", "--authorize", "--expect-head", head)
    assert (code, applied["verdict"], applied["required_gaps"]) == (1, "block", [gap]), applied
    assert all(path.read_bytes() == original for path, original in before.items())
    assert (git(lane, "rev-parse", "HEAD"), git(lane, "write-tree")) == (head, index)
