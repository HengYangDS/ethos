"""Repository paradigm conformance over tracked paths."""

from typing import TYPE_CHECKING

import pytest

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.repair import REPAIR_PREVIEW
from ethos.repository.paradigm.report import paradigm_path_gaps
from ethos.repository.paradigm.report import repository_paradigm_report
from tests.support.paradigm import CONFORMING
from tests.support.paradigm import conforming_checkout
from tests.support.paradigm import paradigm_report
from tests.support.paradigm import python_lines

if TYPE_CHECKING:
    from pathlib import Path

_CODE_CEILING = load_repository_paradigm().parameter_defaults("size")["code_effective_lines"]
_MODULE = "src/sample/module.py"
_PRETTIER = ".config/checks/prettier/prettier.toml"
_TAPLO = ".config/checks/taplo/taplo.toml"
_RUFF = ".config/checks/ruff/ruff.toml"


def _conforming_without(*paths: str) -> dict[str, str]:
    """Return the conforming tree without the given carriers."""
    return {path: text for path, text in CONFORMING.items() if path not in paths}


def test_conforming_repository_passes_with_product_owned_layout(tmp_path: Path) -> None:
    """Different product trees conform when every protocol carrier is in place."""
    report = paradigm_report(tmp_path, CONFORMING)
    assert report["verdict"] == "pass", report
    assert report["required_gaps"] == []
    assert report["next_action"] == ""


@pytest.mark.parametrize(
    ("bound", "target", "gaps"),
    [
        (">=3.11", '"py311"', []),
        (">=3.14", '"py314"', []),
        (">=3.12+local", '"py312"', ["repository_paradigm_module_floor:pyproject.toml"]),
        (">=3.12", "false", [f"repository_paradigm_formatter_setting:{_RUFF}:target-version"]),
        (">=3.12", '""', [f"repository_paradigm_formatter_setting:{_RUFF}:target-version"]),
    ],
)
def test_a_repository_declares_its_own_python_version(
    tmp_path: Path, bound: str, target: str, gaps: list[str]
) -> None:
    """The lower bound and the Ruff target are the repository's own; ETHOS fixes neither."""
    manifest = f'[project]\nname = "sample"\nrequires-python = "{bound}"\n'
    carrier = f"line-length = 100\ntarget-version = {target}\n"
    report = paradigm_report(tmp_path, {**CONFORMING, "pyproject.toml": manifest, _RUFF: carrier})
    assert report["required_gaps"] == gaps


def test_community_health_documents_are_admitted_at_the_root(tmp_path: Path) -> None:
    """GitHub reads these files at the root, so the root catalog admits each of them."""
    documents = ("ACCESSIBILITY.md", "CODE_OF_CONDUCT.md", "SECURITY.md", "SUPPORT.md")
    report = paradigm_report(tmp_path, {**CONFORMING, **dict.fromkeys(documents, "# Policy\n")})
    assert report["verdict"] == "pass", report["required_gaps"]


def test_citation_file_is_admitted_at_the_root_and_not_required(tmp_path: Path) -> None:
    """The root catalog admits `CITATION.cff` for prewrite and the report, and requires none."""
    report = paradigm_report(tmp_path, {**CONFORMING, "CITATION.cff": "cff-version: 1.2.0\n"})
    assert (report["verdict"], report["gaps"]) == ("pass", []), report["gaps"]
    assert paradigm_path_gaps("CITATION.cff") == ()
    without = paradigm_report(tmp_path / "without", CONFORMING)
    assert (without["verdict"], without["gaps"]) == ("pass", []), without["gaps"]


_CARRIER_GAPS = {
    "misplaced-config": (
        {"pytest.ini": "[pytest]\n"},
        "repository_paradigm_root_catalog:pytest.ini",
        "move pytest.ini to .config/checks/pytest/pytest.toml",
    ),
    "agent-entry": (
        {"CLAUDE.md": "@AGENTS.md\n"},
        "repository_paradigm_root_catalog:CLAUDE.md",
        "remove CLAUDE.md from the root",
    ),
    "host-root": (
        {".claude/settings.json": "{}\n"},
        "repository_paradigm_root_catalog:.claude",
        "remove .claude from the root",
    ),
    "legacy-binding": (
        {".ethos/assistants.toml": ""},
        "repository_paradigm_binding_files:.ethos/assistants.toml",
        "move .ethos/assistants.toml into an ETHOS binding file",
    ),
    "binding-state": (
        {".ethos/state/lease.json": "{}\n"},
        "repository_paradigm_binding_files:.ethos/state/lease.json",
        "remove it",
    ),
    "gitattributes": (
        {".gitattributes": "*.png binary\n"},
        "repository_paradigm_text_normalization:.gitattributes",
        "declare `* text=auto eol=lf`",
    ),
    "gitattributes-overridden": (
        {".gitattributes": "* text=auto eol=lf\n* -text\n"},
        "repository_paradigm_text_normalization:.gitattributes",
        "as the last pattern for every file",
    ),
    "editorconfig": (
        {".editorconfig": "[*]\ncharset = utf-8\nend_of_line = crlf\n"},
        "repository_paradigm_text_normalization:.editorconfig",
        "insert_final_newline = true under [*]",
    ),
    "floor": (
        {"pyproject.toml": '[project]\nname = "sample"\nrequires-python = ">=next"\n'},
        "repository_paradigm_module_floor:pyproject.toml",
        "one lower bound >= a version",
    ),
    "floor-absent": (
        {"pyproject.toml": '[project]\nname = "sample"\n'},
        "repository_paradigm_module_floor:pyproject.toml",
        "one lower bound >= a version",
    ),
    "floor-twice": (
        {"pyproject.toml": '[project]\nname = "sample"\nrequires-python = ">=3.11,>=3.12"\n'},
        "repository_paradigm_module_floor:pyproject.toml",
        "one lower bound >= a version",
    ),
    "pyproject-invalid": (
        {"pyproject.toml": "[project\n"},
        "repository_paradigm_module_floor:pyproject.toml",
        "one lower bound >= a version",
    ),
    "project-not-table": (
        {"pyproject.toml": 'project = "flat"\n'},
        "repository_paradigm_module_floor:pyproject.toml",
        "one lower bound >= a version",
    ),
    "specifier-not-text": (
        {"pyproject.toml": '[project]\nname = "sample"\nrequires-python = 312\n'},
        "repository_paradigm_module_floor:pyproject.toml",
        "one lower bound >= a version",
    ),
    "npm-unlocked": (
        {"package.json": '{"devDependencies": {"prettier": "3.9.9"}}\n'},
        "repository_paradigm_module_lock:package.json",
        "lock package.json with package-lock.json",
    ),
    "npm-not-object": (
        {"package.json": "[1, 2]\n"},
        "repository_paradigm_module_lock:package.json",
        "lock package.json with package-lock.json",
    ),
    "npm-invalid": (
        {"package.json": "{invalid\n"},
        "repository_paradigm_module_lock:package.json",
        "lock package.json with package-lock.json",
    ),
    "go-unlocked": (
        {"go.mod": "module example.com/sample\n\nrequire example.com/dependency v1.0.0\n"},
        "repository_paradigm_module_lock:go.mod",
        "lock go.mod with go.sum",
    ),
    "configuration-readme": (
        {".config/README.md": "# Configuration\n"},
        "repository_paradigm_configuration_carrier:.config/README.md",
        "into the documentation",
    ),
    "configuration-by-concern": (
        {".config/checks/secrets/gitleaks.toml": ""},
        "repository_paradigm_configuration_owner:.config/checks/secrets/gitleaks.toml",
        "to .config/checks/gitleaks/gitleaks.toml",
    ),
    "configuration-not-toml": (
        {".config/checks/prettier/.prettierrc.json": "{}\n"},
        "repository_paradigm_configuration_owner:.config/checks/prettier/.prettierrc.json",
        "to .config/checks/prettier/prettier.toml",
    ),
    "configuration-unconsumed": (
        {".config/checks/ci-projection/templates.toml": ""},
        "repository_paradigm_configuration_carrier:.config/checks/ci-projection/templates.toml",
        "or .config/checks/ci-projection/policy.toml",
    ),
    "configuration-under-another-name": (
        {".config/checks/sqlfluff/config.ini": "[sqlfluff]\ndialect = ansi\n"},
        "repository_paradigm_configuration_carrier:.config/checks/sqlfluff/config.ini",
        "or .config/checks/sqlfluff/policy.toml",
    ),
    "configuration-beside-an-ini-carrier": (
        {
            ".config/checks/sqlfluff/.sqlfluff": "[sqlfluff]\ndialect = ansi\n",
            ".config/checks/sqlfluff/config.ini": "[sqlfluff]\ndialect = ansi\n",
        },
        "repository_paradigm_configuration_carrier:.config/checks/sqlfluff/config.ini",
        "or .config/checks/sqlfluff/policy.toml",
    ),
    "configuration-ini-carrier-elsewhere": (
        {".config/checks/sql/.sqlfluff": "[sqlfluff]\ndialect = ansi\n"},
        "repository_paradigm_configuration_owner:.config/checks/sql/.sqlfluff",
        "to .config/checks/sqlfluff/.sqlfluff",
    ),
    "configuration-nested": (
        {".config/checks/coverage/nested/coverage.toml": ""},
        "repository_paradigm_configuration_owner:.config/checks/coverage/nested/coverage.toml",
        "to .config/checks/coverage/coverage.toml",
    ),
    "configuration-owner-name": (
        {".config/checks/Spelling_Rules/policy.toml": ""},
        "repository_paradigm_configuration_owner:.config/checks/Spelling_Rules/policy.toml",
        "in kebab-case",
    ),
    "configuration-loose": (
        {".config/release/supply-chain.toml": ""},
        "repository_paradigm_configuration_group:.config/release/supply-chain.toml",
        "under .config/<checks|release>/<owner>/",
    ),
    "configuration-group": (
        {".config/ethos/state.toml": ""},
        "repository_paradigm_configuration_group:.config/ethos/state.toml",
        "or a toolchain root",
    ),
    "embedded-manifest-table": (
        {
            "pyproject.toml": '[project]\nname = "sample"\nrequires-python = ">=3.12"\n'
            '[tool.pytest.ini_options]\ncache_dir = "build"\n[tool.hatch.version]\npath = "V"\n'
        },
        "repository_paradigm_embedded_policy:pyproject.toml:tool.pytest",
        "move [tool.pytest] to .config/checks/pytest/pytest.toml",
    ),
    "embedded-package-key": (
        {"package.json": '{"prettier": {"printWidth": 100}, "scripts": {}}\n'},
        "repository_paradigm_embedded_policy:package.json:prettier",
        "move the package.json prettier key to .config/checks/prettier/prettier.toml",
    ),
}


@pytest.mark.parametrize(("changes", "gap", "repair"), _CARRIER_GAPS.values(), ids=_CARRIER_GAPS)
def test_paradigm_gap_names_carrier_obligation_and_repair(
    tmp_path: Path, changes: dict[str, str], gap: str, repair: str
) -> None:
    """Each non-conforming carrier yields one named gap with its canonical repair."""
    report = paradigm_report(tmp_path, {**CONFORMING, **changes})
    assert (report["verdict"], report["required_gaps"]) == ("block", [gap])
    # The release age may name the same manifest beside it, once; it reports and requires nothing.
    [detail, *age] = sorted(report["gaps"], key=lambda item: item["obligation"] == "release-age")
    assert [item["obligation"] for item in age] in ([], ["release-age"])
    assert repair in detail["repair"]
    repairable = gap.startswith("repository_paradigm_text_normalization:")
    assert report["next_action"] == (REPAIR_PREVIEW if repairable else detail["repair"])


def test_a_tool_whose_native_file_is_not_toml_keeps_its_catalogued_carrier(tmp_path: Path) -> None:
    """The sqlfluff row admits its INI carrier, which keeps the tool's own file name."""
    carrier = ".config/checks/sqlfluff/.sqlfluff"
    assert load_repository_paradigm().native_carrier(".sqlfluff") == carrier
    report = paradigm_report(tmp_path, {**CONFORMING, carrier: "[sqlfluff]\ndialect = ansi\n"})
    assert report["verdict"] == "pass", report["required_gaps"]


def test_the_sqlfluff_row_names_no_manifest_table_and_no_root_file(tmp_path: Path) -> None:
    """A `[tool.sqlfluff]` table still passes, and a root file is not sent to the carrier."""
    project = CONFORMING["pyproject.toml"] + '\n[tool.sqlfluff.core]\ndialect = "ansi"\n'
    table = paradigm_report(tmp_path / "table", {**CONFORMING, "pyproject.toml": project})
    assert table["verdict"] == "pass", table["required_gaps"]
    root = paradigm_report(tmp_path / "root", {**CONFORMING, ".sqlfluff": "[sqlfluff]\n"})
    assert root["required_gaps"] == ["repository_paradigm_root_catalog:.sqlfluff"]
    repair = "remove .sqlfluff from the root or move it under a product directory"
    assert root["next_action"] == repair


_TYPESCRIPT = ".config/checks/typescript/tsconfig.json"
_FOREIGN_ECOSYSTEMS = {
    "python": ("package.json", "go.mod", "cmd/sample/main.go"),
    "node": ("pyproject.toml", "uv.lock", "noxfile.py", "go.mod", "cmd/sample/main.go"),
    "go": ("pyproject.toml", "uv.lock", "noxfile.py", "package.json"),
    "polyglot": (),
}


@pytest.mark.parametrize("ecosystem", sorted(_FOREIGN_ECOSYSTEMS))
def test_typescript_project_is_admitted_at_its_native_carrier(
    tmp_path: Path, ecosystem: str
) -> None:
    """The relocated project conforms when tsc and Knip are passed it explicitly."""
    files = _conforming_without(*_FOREIGN_ECOSYSTEMS[ecosystem])
    files[_TYPESCRIPT] = '{"compilerOptions": {"checkJs": true}, "include": ["../../../src"]}\n'
    files[".config/checks/knip/knip.toml"] = f'[typescript]\nconfig = "{_TYPESCRIPT}"\n'
    if "package.json" in files:
        files["package.json"] = (
            '{"scripts": {"check:types": "tsc --project ' + _TYPESCRIPT + ' --noEmit", '
            '"check:dead-code": "knip --config .config/checks/knip/knip.toml"}}\n'
        )

    report = paradigm_report(tmp_path, files)

    assert report["verdict"] == "pass", report
    assert paradigm_path_gaps(_TYPESCRIPT) == ()


@pytest.mark.parametrize(
    ("path", "obligation"),
    [
        ("tsconfig.json", "root_catalog"),
        ("jsconfig.json", "root_catalog"),
        (".config/checks/knip/tsconfig.json", "configuration_owner"),
    ],
)
def test_typescript_project_elsewhere_names_its_native_carrier(
    tmp_path: Path, path: str, obligation: str
) -> None:
    """A TypeScript project file anywhere else is a gap whose repair moves it to the carrier."""
    report = paradigm_report(tmp_path, {**CONFORMING, path: "{}\n"})
    assert report["required_gaps"] == [f"repository_paradigm_{obligation}:{path}"]
    assert f"{path} to {_TYPESCRIPT}" in report["next_action"]


def test_missing_entries_and_unlocked_runner_are_reported(tmp_path: Path) -> None:
    """A runner entry needs its module, and entry documents and carriers must be tracked."""
    files = _conforming_without("pyproject.toml", "uv.lock")
    untracked = ("AGENTS.md", "CONTRIBUTING.md", ".gitattributes", ".editorconfig")
    report = paradigm_report(tmp_path, files, untracked=untracked)
    assert report["required_gaps"] == [
        "repository_paradigm_root_catalog:noxfile.py",
        "repository_paradigm_entry_documents:AGENTS.md",
        "repository_paradigm_entry_documents:CONTRIBUTING.md",
        "repository_paradigm_text_normalization:.gitattributes",
        "repository_paradigm_text_normalization:.editorconfig",
    ]


def test_python_module_requires_its_lock(tmp_path: Path) -> None:
    """A tracked Python manifest always needs uv.lock, whatever it declares."""
    report = paradigm_report(tmp_path, _conforming_without("uv.lock"))
    assert report["required_gaps"] == ["repository_paradigm_module_lock:pyproject.toml"]
    assert report["next_action"] == "lock pyproject.toml with uv.lock"


def _damaged_report(root: Path, files: dict[str, str], path: str, damage: bytes | None) -> dict:
    """Track the files, then overwrite one with the damage or delete it, and report again."""
    paradigm_report(root, files)
    if damage is None:
        (root / path).unlink()
    else:
        (root / path).write_bytes(damage)
    return repository_paradigm_report(
        root, tracked_paths=tuple(files), line_endings=conforming_checkout(tuple(files))
    )


def test_every_tracked_file_checks_out_with_lf_under_its_effective_attributes(
    tmp_path: Path,
) -> None:
    """A later or nested override counts as Git resolves it; -text keeps a file's bytes."""
    overrides = {
        "README.md": ("auto", "crlf"),
        "cmd/sample/main.go": ("unspecified", "lf"),
        "content/intro.md": ("auto", "unspecified"),
        "docs/decisions/README.md": ("unset", "lf"),
    }
    report = paradigm_report(tmp_path, CONFORMING, line_endings=overrides)
    assert report["required_gaps"] == [
        f"repository_paradigm_line_ending:{path}" for path in sorted(overrides)[:3]
    ]
    assert "drop the attribute that overrides" in report["next_action"]
    unobserved = repository_paradigm_report(
        tmp_path, tracked_paths=tuple(CONFORMING), line_endings=None
    )
    assert unobserved["required_gaps"] == ["repository_paradigm_line_ending:.gitattributes"]


@pytest.mark.parametrize("damage", [b"\xff\xfe", None], ids=["unreadable", "absent"])
def test_unreadable_tracked_manifest_is_a_gap(tmp_path: Path, damage: bytes | None) -> None:
    """A tracked manifest that cannot be read never passes as unlocked or unfloored."""
    report = _damaged_report(tmp_path, CONFORMING, "pyproject.toml", damage)
    assert report["required_gaps"] == ["repository_paradigm_module_lock:pyproject.toml"]
    repair = "restore a readable pyproject.toml"
    # The release age names the same carrier as unread; it reports and requires nothing.
    module = {"obligation": "module-lock", "carrier": "pyproject.toml", "repair": repair}
    age = {**module, "obligation": "release-age", "repair": f"{repair}, so its release age is read"}
    assert report["gaps"] == [module, age]


@pytest.mark.parametrize(
    ("source", "gaps"),
    [
        (python_lines(_CODE_CEILING), []),
        (python_lines(_CODE_CEILING + 1), [f"repository_paradigm_code_size:{_MODULE}"]),
        ('"""' + "documentation\n" * 600 + '"""\n' + python_lines(_CODE_CEILING), []),
        ("def invalid(\n", [f"repository_paradigm_code_size:{_MODULE}"]),
    ],
    ids=["at-ceiling", "over-ceiling", "docstring-uncounted", "invalid"],
)
def test_every_python_file_shares_one_effective_line_ceiling(
    tmp_path: Path, source: str, gaps: list[str]
) -> None:
    """The ceiling applies without any repository size policy and counts only code."""
    report = paradigm_report(tmp_path, {**CONFORMING, _MODULE: source})
    assert report["required_gaps"] == gaps
    if gaps:
        assert _MODULE in report["next_action"]


@pytest.mark.parametrize("damage", [b"name = '\xff'\n", None], ids=["undecodable", "absent"])
def test_python_size_reads_only_what_exists_as_text(tmp_path: Path, damage: bytes | None) -> None:
    """Undecodable source is a gap; a tracked file deleted from the worktree is not measured."""
    report = _damaged_report(tmp_path, {**CONFORMING, _MODULE: "value = 1\n"}, _MODULE, damage)
    expected = [f"repository_paradigm_code_size:{_MODULE}"] if damage else []
    assert report["required_gaps"] == expected


_RULES = ".ethos/rules.toml"
_REASON = '[paradigm.size.reasons]\ncode_effective_lines = "Parser tables stay whole."\n'
_DECLARED = f"repository_paradigm_size_declaration:{_RULES}:paradigm.size.code_effective_lines"
_OVER = f"repository_paradigm_code_size:{_MODULE}"
_GATE_REASON = '[paradigm.timeout.reasons]\ngate_seconds = "Release tests take ten minutes."\n'
_GATE = f"repository_paradigm_timeout_declaration:{_RULES}:paradigm.timeout.gate_seconds"
_GROUP = f"repository_paradigm_parameter_declaration:{_RULES}:paradigm.timeouts"


@pytest.mark.parametrize(
    ("rules", "lines", "gaps"),
    [
        ("[paradigm.size]\ncode_effective_lines = 400\n", 401, [_OVER]),
        ("[paradigm.size]\ncode_effective_lines = 700\n" + _REASON, 700, []),
        ("[paradigm.size]\ncode_effective_lines = 700\n", 700, [_DECLARED, _OVER]),
        ("[paradigm.size]\ncode_effective_lines = 1200\n" + _REASON, 700, [_DECLARED, _OVER]),
        ("[paradigm.size]\ncode_effective_lines = true\n", 1, [_DECLARED]),
        (
            "[paradigm.size]\nfiles = 400\n",
            1,
            [f"repository_paradigm_size_declaration:{_RULES}:paradigm.size.files"],
        ),
        (
            "[paradigm.size]\ncode_effective_lines = 500\n",
            1,
            [_DECLARED.replace("size_declaration", "binding_restatement")],
        ),
        (
            "[quality.code_size]\ndefault_effective_max_lines = 900\n",
            1,
            [f"repository_paradigm_binding_restatement:{_RULES}:quality.code_size"],
        ),
        ("[paradigm.timeout]\ngit_seconds = 10\n", 1, []),
        ("[paradigm.timeout]\ngate_seconds = 1200\n" + _GATE_REASON, 1, []),
        ("[paradigm.timeout]\ngate_seconds = 1200\n", 1, [_GATE]),
        ("[paradigm.timeout]\ngate_seconds = 9000\n" + _GATE_REASON, 1, [_GATE]),
        ("[paradigm.timeouts]\ngate_seconds = 1200\n", 1, [_GROUP]),
    ],
    ids=[
        "lower",
        "higher-with-reason",
        "higher-without-reason",
        "above-bound",
        "not-an-integer",
        "unknown-key",
        "restates-default",
        "retired-table",
        "timeout-lower",
        "timeout-higher-with-reason",
        "timeout-higher-without-reason",
        "timeout-above-bound",
        "unknown-group",
    ],
)
def test_a_binding_declares_its_ceiling_within_the_contract(
    tmp_path: Path, rules: str, lines: int, gaps: list[str]
) -> None:
    """A repository value applies within the contract's law; any other leaves the default."""
    files = {**CONFORMING, _RULES: rules, _MODULE: python_lines(lines)}
    assert paradigm_report(tmp_path, files)["required_gaps"] == gaps


def test_a_reasoned_higher_ceiling_is_reported_as_a_deviation(tmp_path: Path) -> None:
    """Only a value above the default, with its reason, is listed beside the gaps."""
    rules = "[paradigm.size]\ncode_effective_lines = 700\ndocument_nonblank_lines = 400\n"
    timeout = "[paradigm.timeout]\ngate_seconds = 1200\n" + _GATE_REASON
    report = paradigm_report(tmp_path, {**CONFORMING, _RULES: rules + _REASON + timeout})
    assert report["deviations"] == [
        {
            "parameter": "size.code_effective_lines",
            "value": 700,
            "default": 500,
            "reason": "Parser tables stay whole.",
        },
        {
            "parameter": "timeout.gate_seconds",
            "value": 1200,
            "default": 600,
            "reason": "Release tests take ten minutes.",
        },
    ]
    assert paradigm_report(tmp_path / "plain", CONFORMING)["deviations"] == []


_OTHER_LANGUAGES = {
    "src/channel.go": ("package main\n// Doc.\n", "var v{index} = {index}\n"),
    "src/lib.rs": ("/// Docs.\n#[allow(dead_code)]\n", "const V{index}: u8 = 1;\n"),
    "web/app.mjs": ("#!/usr/bin/env node\n/* a */\n", "const v{index} = {index};\n"),
}


@pytest.mark.parametrize("path", sorted(_OTHER_LANGUAGES))
@pytest.mark.parametrize("extra", [0, 1], ids=["at-ceiling", "over-ceiling"])
def test_every_registered_language_shares_the_code_ceiling(
    tmp_path: Path, path: str, extra: int
) -> None:
    """Comments and documentation never count; a Go, Rust or JavaScript line of code does."""
    head, line = _OTHER_LANGUAGES[path]
    body = "".join(line.format(index=index) for index in range(_CODE_CEILING - 1 + extra))
    report = paradigm_report(tmp_path, {**CONFORMING, path: head + body})
    assert report["required_gaps"] == ([f"repository_paradigm_code_size:{path}"] if extra else [])


def test_received_code_and_data_carriers_stay_outside_the_code_ceiling(tmp_path: Path) -> None:
    """Generated code and data of any length are not measured; the same code authored is."""
    rows = range(900)
    files = {
        **CONFORMING,
        "web/bundle.js": "var v = 1;\n" * 900,
        "data/table.yaml": "".join(f"key{index}: {index}\n" for index in rows),
        "data/table.toml": "".join(f"key{index} = {index}\n" for index in rows),
        "data/table.json": "[\n" + "".join(f"{index},\n" for index in rows) + "0\n]\n",
        "data/table.cue": "".join(f"key{index}: {index}\n" for index in rows),
    }
    assert paradigm_report(tmp_path, files, received=("web/bundle.js",))["required_gaps"] == []
    assert paradigm_report(tmp_path / "authored", files)["required_gaps"] == [
        "repository_paradigm_code_size:web/bundle.js"
    ]


@pytest.mark.parametrize(
    ("key", "renamed"),
    [
        ("python_effective_lines", "code_effective_lines"),
        ("markdown_nonblank_lines", "document_nonblank_lines"),
    ],
)
def test_a_retired_key_names_its_rename(tmp_path: Path, key: str, renamed: str) -> None:
    """A 0.2.0-alpha.22 key leaves the default in force and names the class key."""
    files = {**CONFORMING, _RULES: f"[paradigm.size]\n{key} = 400\n", _MODULE: python_lines(450)}
    report = paradigm_report(tmp_path, files)
    carrier = f"{_RULES}:paradigm.size.{key}"
    assert report["required_gaps"] == [f"repository_paradigm_size_declaration:{carrier}"]
    assert report["next_action"] == f"rename {key} to {renamed}"


@pytest.mark.parametrize(
    ("changes", "gap", "repair"),
    [
        (
            {_PRETTIER: 'printWidth = 80\nproseWrap = "always"\n'},
            "formatter_setting",
            "set proseWrap to 'preserve'",
        ),
        ({_TAPLO: "[formatting]\n"}, "formatter_setting", "column_width"),
        ({_RUFF: "line-length = 100\n"}, "formatter_setting", "py312"),
    ],
    ids=["settings", "nested-setting", "python-target"],
)
def test_each_tracked_carrier_class_names_its_common_formatter(
    tmp_path: Path, changes: dict[str, str | None], gap: str, repair: str
) -> None:
    """A carrier class present in the tree needs its formatter bound with common settings."""
    files = {key: value for key, value in {**CONFORMING, **changes}.items() if value is not None}
    report = paradigm_report(tmp_path, files)
    assert report["verdict"] == "block"
    assert [item for item in report["required_gaps"] if gap in item], report["required_gaps"]
    assert any(repair in detail["repair"] for detail in report["gaps"]), report["gaps"]


def test_the_shipped_formatters_need_no_local_carrier(tmp_path: Path) -> None:
    """Formatted carrier classes run on the shipped settings, so absent carriers are no gap."""
    files = {
        key: value for key, value in CONFORMING.items() if key not in {_PRETTIER, _TAPLO, _RUFF}
    }
    report = paradigm_report(tmp_path, files)
    assert [gap for gap in report["required_gaps"] if "formatter" in gap] == []


def test_formatter_accepted_markdown_layout_conforms(tmp_path: Path) -> None:
    """The shared formatter owns Markdown layout, so a loose list it accepts is no paradigm gap."""
    guide = "content/guide.md"
    loose = "---\nsubject: sample:guide\n---\n\n# Guide\n\n- First.\n\n- Second.\n"

    report = paradigm_report(tmp_path, {**CONFORMING, guide: loose})

    assert [gap for gap in report["gaps"] if gap["carrier"] == guide] == []


def test_a_carrier_class_only_inside_an_immutable_root_needs_no_formatter(tmp_path: Path) -> None:
    """A repository with no current Python needs no Ruff binding, archived files aside."""
    files = _conforming_without("pyproject.toml", "uv.lock", "noxfile.py", _RUFF)
    archived = "openspec/changes/archive/2026-01-01-old/probe.py"
    report = paradigm_report(tmp_path, {**files, archived: "value = 1\n"})
    assert report["required_gaps"] == [], report["required_gaps"]
