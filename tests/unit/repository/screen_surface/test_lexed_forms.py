"""Tests the lexed language screen forms: Go, JavaScript/TypeScript/JSX and Rust."""

from typing import TYPE_CHECKING

import pytest

from tests.unit.repository.screen_surface.support import SCREEN
from tests.unit.repository.screen_surface.support import screen_gaps

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    ("files", "modules", "received", "expected"),
    [
        (
            {"cmd/app/main.go": "package main\n\nfunc main() {\n\tfmt.Println(result)\n}\n"},
            (),
            frozenset(),
            [f"{SCREEN}:cmd/app/main.go"],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(result));\n"},
            (),
            frozenset(),
            [f"{SCREEN}:src/report.mjs"],
        ),
        ({"src/app/notes.go": "package main\n\n// fmt.Println(x)\n"}, (), frozenset(), []),
        ({"tools/setup.sh": "echo done\n"}, (), frozenset(), []),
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
            [f"{SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": "console.log(\n  JSON.stringify(result),\n);\n"},
            ("src/report.mjs",),
            frozenset(),
            [f"{SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": "console.log(\n  JSON.stringify(result, null, 2),\n);\n"},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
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
            [f"{SCREEN}:src/report.mjs"],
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
            [f"{SCREEN}:cmd/app/report.go"],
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
            [f"{SCREEN}:cmd/app/report.go"],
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
            [f"{SCREEN}:src/main.rs"],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify([a, b, c]));\n"},
            ("src/report.mjs",),
            frozenset(),
            [f"{SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(f(a, b, c)));\n"},
            ("src/report.mjs",),
            frozenset(),
            [f"{SCREEN}:src/report.mjs"],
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
            [f"{SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": ("run(() => {\n  console.log(JSON.stringify(\n    x\n  ));\n});\n")},
            ("src/report.mjs",),
            frozenset(),
            [f"{SCREEN}:src/report.mjs"],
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
            [f"{SCREEN}:cmd/app/report.go"],
        ),
        (
            {"src/report.mjs": 'console.log(JSON.stringify(result, ["id", "name"], 2));\n'},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(result, (k, v) => v, 2));\n"},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(result, opts.replacer, 2));\n"},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify({ a: { b: 1 } }, null, 2));\n"},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify({ a: { b: { c: 1 } } }, null, 2));\n"},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify({ a: { b: { c: 1 } } }, null, 0));\n"},
            ("src/report.mjs",),
            frozenset(),
            [f"{SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(f(g(h(x))), null, 2));\n"},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(x, 1, 2));\n"},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {"src/report.mjs": 'console.log(JSON.stringify(x, ["id"], space));\n'},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify({ name, status, code }, null, 2));\n"},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {"src/report.mjs": ("run({ a: 1 }, () => {\n  console.log(JSON.stringify(x));\n});\n")},
            ("src/report.mjs",),
            frozenset(),
            [f"{SCREEN}:src/report.mjs"],
        ),
        (
            {
                "cmd/app/report.go": (
                    'package main\n\nimport (\n\t"encoding/json"\n\t"os"\n)\n\n'
                    "func write(v any) error {\n\treturn json.NewEncoder(\n"
                    "\t\tos.Stdout,\n\t).Encode(v)\n}\n"
                )
            },
            ("cmd/app/report.go",),
            frozenset(),
            [f"{SCREEN}:cmd/app/report.go"],
        ),
        (
            {"src/main.rs": 'fn main() {\n    println!["{}", serde_json::to_string(&v)?];\n}\n'},
            ("src/main.rs",),
            frozenset(),
            [f"{SCREEN}:src/main.rs"],
        ),
        (
            {"src/main.rs": 'fn main() {\n    println!{"{}", v};\n}\n'},
            (),
            frozenset(),
            [f"{SCREEN}:src/main.rs"],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(x, null, 0,));\n"},
            ("src/report.mjs",),
            frozenset(),
            [f"{SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": ("console.log(JSON.stringify(\n  x,\n  null,\n  0,\n));\n")},
            ("src/report.mjs",),
            frozenset(),
            [f"{SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(x, null, 2,));\n"},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(x, null, 0, extra));\n"},
            ("src/report.mjs",),
            frozenset(),
            [f"{SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(x, null,));\n"},
            ("src/report.mjs",),
            frozenset(),
            [f"{SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(x, null, ));\n"},
            ("src/report.mjs",),
            frozenset(),
            [f"{SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": 'console.log(JSON.stringify(x, null, ""));\n'},
            ("src/report.mjs",),
            frozenset(),
            [f"{SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(x, null, ''));\n"},
            ("src/report.mjs",),
            frozenset(),
            [f"{SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(x, null, ``));\n"},
            ("src/report.mjs",),
            frozenset(),
            [f"{SCREEN}:src/report.mjs"],
        ),
        (
            {"src/report.mjs": 'console.log(JSON.stringify(x, null, " "));\n'},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {"src/report.mjs": 'console.log(JSON.stringify(x, null, "0"));\n'},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {"src/report.mjs": "console.log(JSON.stringify(x, null, `\\t`));\n"},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
        (
            {"src/report.mjs": 'const probe = "console.log(JSON.stringify(x, null, 0))";\n'},
            ("src/report.mjs",),
            frozenset(),
            [],
        ),
    ],
    ids=[
        "go-print",
        "js-compact-json",
        "go-comment",
        "shell-no-forms",
        "js-crlf-string",
        "js-crlf-write",
        "js-multiline-compact-json",
        "js-multiline-indented-json",
        "js-json-stringify-undefined-space",
        "js-json-stringify-replacer-space",
        "js-json-stringify-tab-space",
        "js-json-stringify-zero-space",
        "go-json-encoder",
        "go-json-encoder-chained-indent",
        "go-ref-print-marshal",
        "go-multiline-compact-json",
        "rust-multiline-compact-json",
        "js-json-stringify-array-identifiers",
        "js-json-stringify-call-identifiers",
        "js-json-stringify-call-indented",
        "js-arrow-block-compact",
        "js-arrow-block-multiline-compact",
        "go-json-encoder-next-line-setindent",
        "js-json-stringify-array-replacer-space",
        "js-json-stringify-arrow-replacer-space",
        "js-json-stringify-member-replacer-space",
        "js-json-stringify-nested-object-indented",
        "js-json-stringify-deep-object-indented",
        "js-json-stringify-deep-object-zero-space",
        "js-json-stringify-deep-call-indented",
        "js-json-stringify-number-replacer-indented",
        "js-json-stringify-array-replacer-variable-space",
        "js-json-stringify-shorthand-object-indented",
        "js-object-arrow-block-compact",
        "go-json-encoder-multiline",
        "rust-bracket-macro-compact",
        "rust-brace-macro-stdout",
        "js-json-stringify-zero-space-trailing-comma",
        "js-json-stringify-zero-space-multiline-trailing-comma",
        "js-json-stringify-indented-trailing-comma",
        "js-json-stringify-zero-space-extra-arg",
        "js-json-stringify-two-arg-trailing-comma",
        "js-json-stringify-two-arg-trailing-comma-space",
        "js-json-stringify-empty-space",
        "js-json-stringify-empty-single-quote",
        "js-json-stringify-empty-template",
        "js-json-stringify-space-string",
        "js-json-stringify-zero-string",
        "js-json-stringify-template-tab-space",
        "js-string-probe-compact",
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
    assert sorted(screen_gaps(tmp_path, files, modules=modules, received=received)) == expected
