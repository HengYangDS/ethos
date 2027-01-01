"""A conforming repository tree and a report helper for repository paradigm tests."""

from typing import TYPE_CHECKING
from typing import Any

import yaml

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.repair import paradigm_repair_plan
from ethos.repository.paradigm.report import repository_paradigm_report
from ethos.repository.release.changelog import new_changelog

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.repository.paradigm.repair import RepairPlan

_OPENSPEC = load_repository_paradigm().openspec
PARADIGM_OPENSPEC_CONFIG = yaml.safe_dump(
    {"schema": _OPENSPEC.artifact_schema, "rules": _OPENSPEC.rules.model_dump(mode="json")},
    sort_keys=False,
)
# A standard MIT grant and a README that links it, for releasing fixtures.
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
# ETHOS's full proof as the common verification model runs it, a job of each Forge that runs it,
# and the conforming repository's one CI file: the GitHub job.
PROOF_STEP = "mise exec --locked -- ethos prove --host --execute --full --json > report.json"
PROOF_JOBS = {
    "github": f"jobs:\n  verify:\n    steps:\n      - run: {PROOF_STEP}\n",
    "gitlab": f"verify:\n  script:\n    - {PROOF_STEP}\n",
}
PROVING_WORKFLOW = ".github/workflows/verification.yml"
LINKED_README = "# Sample\n\nReleased under the [MIT License](LICENSE).\n"
CONFORMING = {
    "AGENTS.md": f"# Agent Entry\n\n{load_repository_paradigm().root.agents_entry}\n",
    "CONTRIBUTING.md": "# Contributing\n",
    "README.md": "# Sample\n",
    ".gitattributes": "* text=auto eol=lf\n",
    ".editorconfig": (
        "root = true\n\n# all files\n[*]\ncharset = UTF-8\nend_of_line = lf\n"
        "insert_final_newline = true\n\n[*.py]\nindent_size = 4\n"
    ),
    # The project table stays last: a case that appends a line to this text adds a project field.
    "pyproject.toml": (
        '[tool.uv]\nexclude-newer = "24 hours"\n\n'
        '[project]\nname = "sample"\nrequires-python = ">=3.12,<3.15"\n'
    ),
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
    "docs/decisions/README.md": (
        "---\nsubject: sample:decisions\n---\n\n# Decisions\n\n| Record | Date |\n| --- | --- |\n"
        "| [DR-0001: Layout](dr-0001-layout.md) | 2026-01-01 |\n"
    ),
    "docs/decisions/dr-0001-layout.md": (
        "---\nsubject: sample:layout\nrole: decision\ndate: 2026-01-01\n---\n\n# Layout\n"
    ),
    ".config/miserc.toml": "",
    ".config/mise/config.toml": (
        '[settings]\nlocked = true\n\n[tasks]\nbootstrap = "uv sync --locked"\n'
        'check = "uv run nox -s check"\nfix = "uv run nox -s fix"\n\n'
        '[env]\nnpm_config_min_release_age = "1"\n'
    ),
    ".config/mise/mise.lock": "",
    ".config/npm/npmrc": "",
    ".config/ci/pipeline.cue": "",
    PROVING_WORKFLOW: PROOF_JOBS["github"],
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
    missing: tuple[str, ...] = (),
    line_endings: dict[str, tuple[str, str]] | None = None,
) -> dict[str, Any]:
    """Write the files under root and evaluate the paradigm over the tracked ones.

    Every tracked file checks out with LF unless `line_endings` gives its Git attributes; a path in
    `missing` is tracked but not written, as an unstaged deletion leaves it.
    """
    for relative, content in files.items():
        if relative in missing:
            continue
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


def repair_plan(root: Path, changes: dict[str, str | None]) -> tuple[RepairPlan, dict[str, str]]:
    """Write the conforming tree with changes, None removing a carrier, then plan its repairs."""
    merged = {**CONFORMING, **changes}
    files = {path: text for path, text in merged.items() if text is not None}
    gaps = [ParadigmGap(**gap) for gap in paradigm_report(root, files)["gaps"]]
    return paradigm_repair_plan(root, gaps, tracked=frozenset(files)), files


def apply_plan(root: Path, plan: RepairPlan, files: dict[str, str], prefix: str = "") -> list[str]:
    """Write the planned edits, deleting removed carriers, and return the gaps left by prefix."""
    repaired = dict(files)
    for edit in plan.edits:
        if edit.after is None:
            repaired.pop(edit.path)
            (root / edit.path).unlink()
        else:
            repaired[edit.path] = edit.after
    gaps = paradigm_report(root, repaired)["required_gaps"]
    return [gap for gap in gaps if gap.startswith(prefix)]
