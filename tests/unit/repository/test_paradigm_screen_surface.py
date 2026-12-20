"""Tests screen surface: declared modules own screen writes; raw writes and compact JSON report."""

from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.screen_output import SCREEN_OUTPUT
from ethos.repository.paradigm.screen_output import STRUCTURED_LOGGING
from ethos.repository.paradigm.screen_output import screen_output_gaps
from ethos.repository.profile import RepositoryProfileDeclaration
from tests.support.governed_repository import write_test_profile
from tests.support.governed_repository import write_tree

if TYPE_CHECKING:
    from pathlib import Path

_DEFAULT_FILES = {"src/app/run.py": 'COMMAND = ("uv", "run", "--offline")\n'}
_PROFILE = ".ethos/profile.toml"
_SCREEN = "repository_paradigm_screen_output"
_LOG = "repository_paradigm_structured_logging"


def _gaps(
    root: Path,
    files: dict[str, str],
    *,
    modules: tuple[str, ...] = (),
    received: frozenset[str] = frozenset(),
) -> dict[str, str]:
    write_tree(root, files)
    tracked = frozenset(files)
    if modules:
        write_test_profile(root, screen={"modules": list(modules)})
        tracked |= {_PROFILE}
    paradigm = load_repository_paradigm()
    gaps = screen_output_gaps(paradigm, root, tracked - received, tracked)
    return {gap.required_gap: gap.repair for gap in gaps}


@pytest.mark.parametrize(
    ("files", "modules", "received", "expected"),
    [
        (
            {"src/app/presentation.py": "print(result)\n"},
            ("src/app/presentation.py",),
            frozenset(),
            [],
        ),
        (_DEFAULT_FILES, ("src/app/gone.py",), frozenset(), [f"{_SCREEN}:{_PROFILE}"]),
        (
            {"internal/terminal/render.go": "package main\n\nfunc main() {\n\tfmt.Println(r)\n}\n"},
            ("internal/terminal/",),
            frozenset(),
            [],
        ),
        (
            {"src/app/cli.py": "print(result)\n"},
            (),
            frozenset(),
            [f"{_SCREEN}:src/app/cli.py"],
        ),
        (
            {"src/app/presentation.py": 'print(json.dumps({"ok": True}, sort_keys=True))\n'},
            ("src/app/presentation.py",),
            frozenset(),
            [f"{_SCREEN}:src/app/presentation.py"],
        ),
        (
            {"src/app/presentation.py": 'print(json.dumps({"ok": True}, indent=2))\n'},
            ("src/app/presentation.py",),
            frozenset(),
            [],
        ),
        ({"src/app/probe.py": 'SCRIPT = """\nprint(x)\n"""\n'}, (), frozenset(), []),
        ({"src/app/template.py": 'LINE = f"""\n{print}\n"""\n'}, (), frozenset(), []),
        (
            {"src/app/template.py": 'LINE = f"value {print(x)}"\n'},
            (),
            frozenset(),
            [f"{_SCREEN}:src/app/template.py"],
        ),
        ({"tests/test_cli.py": "print(captured)\n"}, (), frozenset(), []),
        (
            {"cmd/app/main.go": "package main\n\nfunc main() {\n\tfmt.Println(result)\n}\n"},
            (),
            frozenset(),
            [f"{_SCREEN}:cmd/app/main.go"],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(result));\n"},
            (),
            frozenset(),
            [f"{_SCREEN}:src/report.mjs"],
        ),
        (
            {"src/app/cli.py": "print(error, file=sys.stderr)\n"},
            (),
            frozenset(),
            [f"{_LOG}:src/app/cli.py"],
        ),
        (
            {
                "internal/admission/events.py": (
                    'sys.stderr.write(json.dumps(event, sort_keys=True) + "\\n")\n'
                )
            },
            ("internal/admission/events.py",),
            frozenset(),
            [],
        ),
        (
            {"src/app/runner.py": "print(json.dumps(event), file=sys.stderr)\n"},
            (),
            frozenset(),
            [f"{_LOG}:src/app/runner.py"],
        ),
        ({"src/app/notes.go": "package main\n\n// fmt.Println(x)\n"}, (), frozenset(), []),
        ({"tools/setup.sh": "echo done\n"}, (), frozenset(), []),
        (
            {"vendor/lib/print.go": "package main\n\nfunc main() {\n\tfmt.Println(result)\n}\n"},
            (),
            frozenset({"vendor/lib/print.go"}),
            [],
        ),
        ({"src/app/template.py": 'LINE = t"print(x)"\n'}, (), frozenset(), []),
        (
            {"src/app/template.py": 'LINE = t"value {print(x)}"\n'},
            (),
            frozenset(),
            [f"{_SCREEN}:src/app/template.py"],
        ),
        ({"src/app/doc.py": 'A = "x\u2028print(1)"\nB = "print(2)"\n'}, (), frozenset(), []),
        (
            {"src/app/doc.py": 'A = "x\u2028print(1)"\nprint(2)\n'},
            (),
            frozenset(),
            [f"{_SCREEN}:src/app/doc.py"],
        ),
        (
            {
                "src/report.mjs": "".join(
                    f"const value{index} = {index};\r\n" for index in range(13)
                )
                + 'const label = "log console.log(";\r\n'
            },
            (),
            frozenset(),
            [],
        ),
        (
            {
                "src/report.mjs": "".join(
                    f"const value{index} = {index};\r\n" for index in range(13)
                )
                + "console.log(result);\r\n"
            },
            (),
            frozenset(),
            [f"{_SCREEN}:src/report.mjs"],
        ),
        (
            {"src/app/cli.py": "print(\n    error,\n    file=sys.stderr,\n)\n"},
            (),
            frozenset(),
            [f"{_LOG}:src/app/cli.py"],
        ),
        (
            {"src/app/cli.py": "print(result, \\\n    file=sys.stderr)\n"},
            (),
            frozenset(),
            [f"{_LOG}:src/app/cli.py"],
        ),
        (
            {
                "src/app/presentation.py": (
                    'print(\n    json.dumps({"ok": True}, sort_keys=True),\n)\n'
                )
            },
            ("src/app/presentation.py",),
            frozenset(),
            [f"{_SCREEN}:src/app/presentation.py"],
        ),
        (
            {"src/report.mjs": "console.log(\n  JSON.stringify(result),\n);\n"},
            ("src/report.mjs",),
            frozenset(),
            [f"{_SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": "console.log(\n  JSON.stringify(result, null, 2),\n);\n"},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        ({"src/app/cli.test.ts": "console.log(captured)\n"}, (), frozenset(), []),
        ({"src/app/View.spec.tsx": "console.log(captured)\n"}, (), frozenset(), []),
        (
            {"src/report.mjs": "console.log(JSON.stringify(result, undefined, 2));\n"},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(result, replacer, 2));\n"},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(result, null, '\\t'));\n"},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(result, null, 0));\n"},
            ("src/report.mjs",),
            frozenset(),
            [f"{_SCREEN}:src/report.mjs"],
        ),
        (
            {
                "cmd/app/report.go": (
                    'package main\n\nimport (\n\t"encoding/json"\n\t"os"\n)\n\n'
                    "func write(v any) error {\n\tenc := json.NewEncoder(os.Stdout)\n"
                    "\treturn enc.Encode(v)\n}\n"
                )
            },
            ("cmd/app/report.go",),
            frozenset(),
            [f"{_SCREEN}:cmd/app/report.go"],
        ),
        (
            {
                "cmd/app/report.go": (
                    'package main\n\nimport (\n\t"encoding/json"\n\t"os"\n)\n\n'
                    "func write(v any) error {\n"
                    '\treturn json.NewEncoder(os.Stdout).SetIndent("", "  ").Encode(v)\n}\n'
                )
            },
            ("cmd/app/report.go",),
            frozenset(),
            [],
        ),
        (
            {"src/app/cli.py": "print(result, file=sys.stdout)\n"},
            (),
            frozenset(),
            [f"{_SCREEN}:src/app/cli.py"],
        ),
        (
            {"src/app/cli.py": "print(result); file = open(path)\n"},
            (),
            frozenset(),
            [f"{_SCREEN}:src/app/cli.py"],
        ),
        (
            {"src/app/presentation.py": "print(json.dumps(result), file=sys.stdout)\n"},
            ("src/app/presentation.py",),
            frozenset(),
            [f"{_SCREEN}:src/app/presentation.py"],
        ),
        (
            {"src/app/presentation.py": "print(json.dumps(result, indent=2), file=sys.stdout)\n"},
            ("src/app/presentation.py",),
            frozenset(),
            [],
        ),
        (
            {
                "cmd/app/report.go": (
                    "package main\n\nfunc main() {\n\tp := fmt.Print; json.Marshal(v)\n\t_ = p\n}\n"
                )
            },
            ("cmd/app/report.go",),
            frozenset(),
            [],
        ),
        (
            {
                "cmd/app/report.go": (
                    "package main\n\nfunc main() {\n"
                    "\tfmt.Println(\n\t\tstring(json.Marshal(v)),\n\t)\n}\n"
                )
            },
            ("cmd/app/report.go",),
            frozenset(),
            [f"{_SCREEN}:cmd/app/report.go"],
        ),
        (
            {
                "src/main.rs": (
                    "fn main() {\n    println!(\n"
                    "        serde_json::to_string(&value)?\n    );\n}\n"
                )
            },
            ("src/main.rs",),
            frozenset(),
            [f"{_SCREEN}:src/main.rs"],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify([a, b, c]));\n"},
            ("src/report.mjs",),
            frozenset(),
            [f"{_SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(f(a, b, c)));\n"},
            ("src/report.mjs",),
            frozenset(),
            [f"{_SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(f(a, b), null, 2));\n"},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {
                "src/report.mjs": (
                    "run(() => {\n  console.log(JSON.stringify(x));\n"
                    "  const y = JSON.stringify(z, null, 2);\n});\n"
                )
            },
            ("src/report.mjs",),
            frozenset(),
            [f"{_SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": ("run(() => {\n  console.log(JSON.stringify(\n    x\n  ));\n});\n")},
            ("src/report.mjs",),
            frozenset(),
            [f"{_SCREEN}:src/report.mjs"],
        ),
        (
            {
                "cmd/app/report.go": (
                    'package main\n\nimport (\n\t"encoding/json"\n\t"os"\n)\n\n'
                    "func write(v any) error {\n\tenc := json.NewEncoder(os.Stdout)\n"
                    '\tenc.SetIndent("", "  ")\n\treturn enc.Encode(v)\n}\n'
                )
            },
            ("cmd/app/report.go",),
            frozenset(),
            [f"{_SCREEN}:cmd/app/report.go"],
        ),
    ],
    ids=[
        "declared-module",
        "stale-entry",
        "directory-root",
        "stdout-outside",
        "compact-json-declared",
        "indented-json-declared",
        "string-literal",
        "f-string-literal",
        "f-string-expression",
        "test-file",
        "go-print",
        "js-compact-json",
        "stderr-outside",
        "stderr-json-declared",
        "stderr-json-outside",
        "go-comment",
        "shell-no-forms",
        "received",
        "t-string-literal",
        "t-string-expression",
        "python-line-break-offsets",
        "python-line-break-offsets-control",
        "js-crlf-string",
        "js-crlf-write",
        "python-multiline-stderr",
        "python-backslash-continuation",
        "python-multiline-compact-json",
        "js-multiline-compact-json",
        "js-multiline-indented-json",
        "typescript-test-file",
        "tsx-spec-file",
        "js-json-stringify-undefined-space",
        "js-json-stringify-replacer-space",
        "js-json-stringify-tab-space",
        "js-json-stringify-zero-space",
        "go-json-encoder",
        "go-json-encoder-chained-indent",
        "python-file-stdout",
        "python-semicolon-file",
        "python-compact-json-file-stdout",
        "python-indented-json-file-stdout",
        "go-ref-print-marshal",
        "go-multiline-compact-json",
        "rust-multiline-compact-json",
        "js-json-stringify-array-identifiers",
        "js-json-stringify-call-identifiers",
        "js-json-stringify-call-indented",
        "js-arrow-block-compact",
        "js-arrow-block-multiline-compact",
        "go-json-encoder-next-line-setindent",
    ],
)
def test_screen_output_reports_writes_outside_declared_modules_and_compact_json(
    tmp_path: Path,
    *,
    files: dict[str, str],
    modules: tuple[str, ...],
    received: frozenset[str],
    expected: list[str],
) -> None:
    """Only declared modules write the screen; compact JSON reports even inside one."""
    assert sorted(_gaps(tmp_path, files, modules=modules, received=received)) == expected


def test_the_screen_obligations_report_and_do_not_block() -> None:
    """Both obligations enter as reporting, so their gaps never block."""
    paradigm = load_repository_paradigm()
    assert {SCREEN_OUTPUT, STRUCTURED_LOGGING} <= set(paradigm.reporting)


def test_an_invalid_profile_reports_nothing(tmp_path: Path) -> None:
    """An invalid profile is reported by the profile check; the screen scan stays quiet."""
    write_tree(tmp_path, {"src/app/cli.py": "print(result)\n", _PROFILE: "not = [valid\n"})
    tracked = frozenset({"src/app/cli.py", _PROFILE})
    gaps = screen_output_gaps(load_repository_paradigm(), tmp_path, tracked, tracked)
    assert list(gaps) == []


@pytest.mark.parametrize(
    "payload",
    [
        {"screen": {"modules": "src/app/cli.py"}},
        {"screen": {"modules": [1]}},
        {"screen": {"module": ["src/app/cli.py"]}},
        {"screen": ["src/app/cli.py"]},
    ],
    ids=["string-not-list", "number-entry", "unknown-key", "list-not-table"],
)
def test_a_malformed_screen_section_is_refused(payload: dict[str, object]) -> None:
    """The profile declaration refuses a screen section whose shape is not a list of paths."""
    with pytest.raises(ValidationError):
        RepositoryProfileDeclaration.model_validate({"profile_id": "sample", **payload})
