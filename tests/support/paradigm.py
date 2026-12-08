"""A conforming repository tree and a report helper for repository paradigm tests."""

import tomllib
from typing import TYPE_CHECKING

import yaml

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.report import repository_paradigm_report
from ethos.repository.release.changelog import new_changelog

if TYPE_CHECKING:
    from pathlib import Path

_OPENSPEC = load_repository_paradigm().openspec
PARADIGM_OPENSPEC_CONFIG = yaml.safe_dump(
    {"schema": _OPENSPEC.artifact_schema, "rules": _OPENSPEC.rules.model_dump(mode="json")},
    sort_keys=False,
)
# A standard grant and a README that links it, for releasing fixtures; a fixture without a package
# manifest declares the license with `declare_release_license`.
MIT_GRANT = (
    "MIT License\n\nCopyright (c) 2026 Sample Authors\n\n"
    "Permission is hereby granted, free of charge, to any person obtaining a copy of this "
    'software and associated documentation files (the "Software"), to deal in the Software '
    "without restriction, including without limitation the rights to use, copy, modify, merge, "
    "publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons "
    "to whom the Software is furnished to do so, subject to the following conditions:\n\n"
    "The above copyright notice and this permission notice shall be included in all copies or "
    "substantial portions of the Software.\n\n"
    'THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, '
    "INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR "
    "PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE "
    "FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR "
    "OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER "
    "DEALINGS IN THE SOFTWARE.\n"
)
LINKED_README = "# Sample\n\nReleased under the [MIT License](LICENSE).\n"


def declare_release_license(text: str) -> str:
    """Declare MIT under `[release]`, the release binding's last table in these fixtures."""
    table = "" if "[release]\n" in text else "\n[release]\n"
    declared = f'{text.rstrip(chr(10))}\n{table}license = "MIT"\n'
    if tomllib.loads(declared)["release"]["license"] != "MIT":
        message = "the release binding's last table is not [release]"
        raise ValueError(message)
    return declared


CONFORMING = {
    "AGENTS.md": f"# Agent Entry\n\n{load_repository_paradigm().root.agents_entry}\n",
    "CONTRIBUTING.md": "# Contributing\n",
    "README.md": "# Sample\n",
    ".gitattributes": "* text=auto eol=lf\n",
    ".editorconfig": (
        "root = true\n\n# all files\n[*]\ncharset = UTF-8\nend_of_line = lf\n"
        "insert_final_newline = true\n\n[*.py]\nindent_size = 4\n"
    ),
    "pyproject.toml": '[project]\nname = "sample"\nrequires-python = ">=3.12,<3.15"\n',
    "uv.lock": "version = 1\n",
    "noxfile.py": "",
    "package.json": '{"scripts": {"check": "node check.mjs"}}\n',
    "go.mod": "module example.com/sample\n",
    ".ethos/profile.toml": 'profile_id = "sample"\n',
    # Every governed repository keeps a version identity, whether or not it tags releases.
    "VERSION": "0.1.0\n",
    "CHANGELOG.md": new_changelog(),
    "cmd/sample/main.go": "package main\n",
    "content/intro.md": "# Intro\n",
    "docs/decisions/README.md": "---\nsubject: sample:decisions\n---\n\n# Decisions\n",
    "docs/decisions/decision-index.md": "---\nsubject: sample:index\n---\n\n# Index\n",
    "docs/decisions/dr-0001-layout.md": "---\nsubject: sample:layout\n---\n\n# Layout\n",
    ".config/miserc.toml": "",
    ".config/mise/config.toml": (
        '[settings]\nlocked = true\n\n[tasks]\nbootstrap = "uv sync --locked"\n'
        'check = "uv run nox -s check"\nfix = "uv run nox -s fix"\n'
    ),
    ".config/mise/mise.lock": "",
    ".config/npm/npmrc": "",
    ".config/ci/pipeline.cue": "",
    ".config/checks/ruff/ruff.toml": 'line-length = 100\ntarget-version = "py312"\n',
    ".config/checks/prettier/prettier.toml": 'printWidth = 100\nproseWrap = "preserve"\n',
    ".config/checks/taplo/taplo.toml": "[formatting]\ncolumn_width = 100\n",
    ".config/checks/gitleaks/gitleaksignore": "",
    ".config/checks/coverage/coverage.toml": "",
    ".config/checks/architecture-projection/policy.toml": "",
    ".config/checks/vale/vale.ini": "",
    ".config/checks/vale/styles/plain/rule.yml": "",
    ".config/release/goreleaser/.goreleaser.yaml": "",
    "openspec/config.yaml": PARADIGM_OPENSPEC_CONFIG,
}


def paradigm_report(
    root: Path,
    files: dict[str, str],
    *,
    untracked: tuple[str, ...] = (),
    received: tuple[str, ...] = (),
    line_endings: dict[str, tuple[str, str]] | None = None,
) -> dict[str, object]:
    """Write the files under root and evaluate the paradigm over the tracked ones.

    Every tracked file checks out with LF unless `line_endings` gives its Git attributes.
    """
    for relative, content in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    tracked = tuple(path for path in files if path not in untracked)
    return repository_paradigm_report(
        root,
        tracked_paths=tracked,
        received_paths=received,
        line_endings=conforming_checkout(tracked) | (line_endings or {}),
    )


def conforming_checkout(tracked: tuple[str, ...]) -> dict[str, tuple[str, str]]:
    """Return the Git text and eol attributes the shared rule gives every tracked file."""
    return dict.fromkeys(tracked, ("auto", "lf"))


def python_lines(count: int) -> str:
    """Return `count` one-line assignments: Python source of exactly `count` effective lines."""
    return "".join(f"value_{index} = {index}\n" for index in range(count))
