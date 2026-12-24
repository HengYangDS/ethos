"""Tests the Python screen forms: stdout, stderr and compact JSON, blanked and joined first."""

from typing import TYPE_CHECKING

import pytest

from tests.unit.repository.screen_surface.support import LOG
from tests.unit.repository.screen_surface.support import SCREEN
from tests.unit.repository.screen_surface.support import screen_gaps

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    ("path", "source", "declared", "obligation"),
    [
        (
            "src/app/presentation.py",
            'print(json.dumps({"ok": True}, sort_keys=True))\n',
            True,
            SCREEN,
        ),
        ("src/app/presentation.py", 'print(json.dumps({"ok": True}, indent=2))\n', True, ""),
        ("src/app/probe.py", 'SCRIPT = """\nprint(x)\n"""\n', False, ""),
        ("src/app/template.py", 'LINE = f"""\n{print}\n"""\n', False, ""),
        ("src/app/template.py", 'LINE = f"value {print(x)}"\n', False, SCREEN),
        ("src/app/template.py", 'LINE = t"print(x)"\n', False, ""),
        ("src/app/template.py", 'LINE = t"value {print(x)}"\n', False, SCREEN),
        ("src/app/doc.py", 'A = "x\u2028print(1)"\nB = "print(2)"\n', False, ""),
        ("src/app/doc.py", 'A = "x\u2028print(1)"\nprint(2)\n', False, SCREEN),
        ("src/app/cli.py", "print(\n    error,\n    file=sys.stderr,\n)\n", False, LOG),
        ("src/app/cli.py", "print(result, \\\n    file=sys.stderr)\n", False, LOG),
        (
            "src/app/presentation.py",
            'print(\n    json.dumps({"ok": True}, sort_keys=True),\n)\n',
            True,
            SCREEN,
        ),
        ("src/app/cli.py", "print(error, file=sys.stderr)\n", False, LOG),
        (
            "internal/admission/events.py",
            'sys.stderr.write(json.dumps(event, sort_keys=True) + "\\n")\n',
            True,
            "",
        ),
        ("src/app/runner.py", "print(json.dumps(event), file=sys.stderr)\n", False, LOG),
        ("src/app/cli.py", "print(result, file=sys.stdout)\n", False, SCREEN),
        ("src/app/cli.py", "print(result); file = open(path)\n", False, SCREEN),
        ("src/app/presentation.py", "print(json.dumps(result), file=sys.stdout)\n", True, SCREEN),
        (
            "src/app/presentation.py",
            "print(json.dumps(result, indent=2), file=sys.stdout)\n",
            True,
            "",
        ),
        ("src/app/cli.py", "print(load(file=p))\n", False, SCREEN),
        ("src/app/cli.py", "print(file == path)\n", False, SCREEN),
        ("src/app/cli.py", "print(dump(x, file=sys.stderr))\n", False, SCREEN),
        ("src/app/cli.py", "print(f(g(x)), file=sys.stderr)\n", False, LOG),
        ("src/app/cli.py", "print(f(g(h(x))), file=sys.stderr)\n", False, LOG),
        ("src/app/cli.py", "print(f(g(h(x))), file=sys.stdout)\n", False, SCREEN),
        (
            "src/app/presentation.py",
            (
                'print(\n    json.dumps(\n        {\n            "ok": True,\n        },\n'
                "        indent=2,\n    )\n)\n"
            ),
            True,
            "",
        ),
        ("src/app/cli.py", 'print({"a":\n1}, file=sys.stderr)\n', False, LOG),
        (
            "src/app/emit.py",
            'data = {\n    "frame": print(frame),\n    "body": json.dumps(x),\n}\n',
            True,
            "",
        ),
        ("src/app/emit.py", "print(frame); print(json.dumps(log), file=sys.stderr)\n", True, ""),
        ("src/app/emit.py", "print(frame); payload = json.dumps(data)\n", True, ""),
        ("src/app/cli.py", "print(frame); file = sys.stderr\n", False, SCREEN),
        (
            "src/app/emit.py",
            'render({\n    "frame": print(frame),\n    "body": json.dumps(x),\n})\n',
            True,
            "",
        ),
        (
            "src/app/emit.py",
            "payload = print(json.dumps(x)), json.dumps(y, indent=2)\n",
            True,
            SCREEN,
        ),
        (
            "src/app/emit.py",
            'print(json.dumps(x), render({"b": json.dumps(y, indent=2)}))\n',
            True,
            SCREEN,
        ),
        ("src/app/presentation.py", 'print(f"value {json.dumps(x)}")\n', True, SCREEN),
    ],
    ids=[
        "compact-json-declared",
        "indented-json-declared",
        "string-literal",
        "f-string-literal",
        "f-string-expression",
        "t-string-literal",
        "t-string-expression",
        "python-line-break-offsets",
        "python-line-break-offsets-control",
        "python-multiline-stderr",
        "python-backslash-continuation",
        "python-multiline-compact-json",
        "stderr-outside",
        "stderr-json-declared",
        "stderr-json-outside",
        "python-file-stdout",
        "python-semicolon-file",
        "python-compact-json-file-stdout",
        "python-indented-json-file-stdout",
        "python-nested-file-named",
        "python-file-equals-compare",
        "python-nested-file-arg",
        "python-nested-call-stderr",
        "python-nested-call-stderr-depth-three",
        "python-nested-call-stdout-depth-three",
        "python-multiline-dict-compact-json",
        "python-multiline-dict-stderr",
        "python-top-level-dict-lines-stay-apart",
        "python-semicolon-compact-json-stderr",
        "python-semicolon-compact-json",
        "python-semicolon-stderr",
        "python-dict-call-sibling-stdout",
        "python-print-sibling-indent-bounded",
        "python-print-dict-entry-indent-bounded",
        "python-fstring-compact-json",
    ],
)
def test_a_write_or_compact_json_is_reported_unless_its_module_is_declared(
    tmp_path: Path, *, path: str, source: str, declared: bool, obligation: str
) -> None:
    """Only declared modules write the screen; compact JSON reports even inside one."""
    gaps = screen_gaps(tmp_path, {path: source}, modules=(path,) if declared else ())
    assert list(gaps) == ([f"{obligation}:{path}"] if obligation else [])
