"""Default forge templates: one source per issue kind, rendered for GitHub and GitLab.

GitHub issue forms are the source of each issue kind; the GitLab Markdown template is their
mirror: the same field headings in the same order, each field's hint as an HTML comment, and a
required checkbox as a checklist item. The pull request and merge request templates are one
Markdown text on both forges. Every default's first line is its provenance marker; a file at
a default path without that line is the repository's own. `.ethos/templates.toml` maps a
kind to `default`, `own` or `none`.
"""

import subprocess
from typing import TYPE_CHECKING
from typing import Literal
from typing import NamedTuple
from urllib.parse import urlsplit

import yaml

from ethos.repository.paradigm.gap import Handler
from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.gap import Repair
from ethos.repository.paradigm.gap import carrier_text
from ethos.repository.paradigm.gap import toml_document
from ethos.repository.paradigm.gap import tracked_text
from ethos.repository.paradigm.gap import without_mark
from ethos.repository.paradigm.parameters import seconds

if TYPE_CHECKING:
    from collections.abc import Iterator
    from collections.abc import Mapping
    from pathlib import Path

    from ethos.contracts.paradigm.declaration import RepositoryParadigm

OBLIGATION = "forge-templates"
KINDS = ("change", "bug", "feature", "task")
CHOICES = ("default", "own", "none")
MARKER_VERSION = "v1"
MARKDOWN_MARKER = f"<!-- ethos:template default {MARKER_VERSION} -->"
YAML_MARKER = f"# ethos:template default {MARKER_VERSION}"
CHOOSER = ".github/ISSUE_TEMPLATE/config.yml"
_GITHUB_SCP = "git@" + "github.com:"
PATHS: dict[str, dict[str, str]] = {
    "github": {
        "change": ".github/PULL_REQUEST_TEMPLATE.md",
        "bug": ".github/ISSUE_TEMPLATE/bug_report.yml",
        "feature": ".github/ISSUE_TEMPLATE/feature_request.yml",
        "task": ".github/ISSUE_TEMPLATE/task.yml",
    },
    "gitlab": {
        "change": ".gitlab/merge_request_templates/Default.md",
        "bug": ".gitlab/issue_templates/Bug.md",
        "feature": ".gitlab/issue_templates/Feature.md",
        "task": ".gitlab/issue_templates/Task.md",
    },
}
_CHANGE = f"""{MARKDOWN_MARKER}
## What and why

<!-- What changes, and the problem it solves. -->

## Related issue

Closes #<!-- issue number, or "N/A" -->

## How was this tested

<!-- Commands run and their result; "not run" is fine if explained. -->

## Breaking change / user-facing note

<!-- "None", or what breaks and what users must do. -->

## AI disclosure

<!-- Did you use an AI tool for code or description? Say which and for what.
     The author remains responsible for all changes. -->

- [ ] Tests added or updated (or not applicable)
- [ ] Docs updated (or not applicable)
"""


class Check(NamedTuple):
    """One checkbox of an issue kind, required or not."""

    label: str
    required: bool = False


class Field(NamedTuple):
    """One field of an issue kind: its heading, hint and control."""

    label: str
    hint: str
    required: bool = False
    control: Literal["textarea", "input"] = "textarea"
    render: str = ""
    placeholder: str = ""


class IssueKind(NamedTuple):
    """One issue kind: the single source of its GitHub form and GitLab mirror."""

    name: str
    description: str
    guidance: str
    fields: tuple[Field, ...]
    checks: tuple[Check, ...] = ()


ISSUE_KINDS: dict[str, IssueKind] = {
    "bug": IssueKind(
        "Bug report",
        "Something does not work as documented.",
        "Do not report security vulnerabilities here; follow SECURITY.md and report privately. "
        "Search existing issues before opening a new one.",
        (
            Field("What happened", "Describe the problem in one or two sentences.", required=True),
            Field(
                "Steps to reproduce", "The smallest sequence that shows the problem.", required=True
            ),
            Field("Expected", "What you expected to happen."),
            Field(
                "Actual / logs", "What happened instead; paste error output or logs.", render="text"
            ),
            Field("Version", "The release or commit you ran.", required=True, control="input"),
            Field(
                "Environment",
                "Operating system, runtime and any relevant tool versions.",
                placeholder="macOS 15, Python 3.14",
            ),
        ),
        (Check("I searched existing issues", required=True),),
    ),
    "feature": IssueKind(
        "Feature request",
        "A capability or behavior change you would like to see.",
        "Describe the problem before the solution.",
        (
            Field(
                "Problem / use case",
                "What you are trying to do and why the current behavior falls short.",
                required=True,
            ),
            Field("Proposed solution", "What you would like to happen."),
            Field("Alternatives considered", "Other ways you considered or tried."),
            Field(
                "Prior discussion link",
                "A link to any earlier issue or discussion.",
                control="input",
            ),
        ),
    ),
    "task": IssueKind(
        "Task",
        "A bounded piece of work with an observable result.",
        "State the goal and how completion is checked.",
        (
            Field("Goal", "What should be true when this task is done.", required=True),
            Field("Scope / acceptance", "What is in scope, and how completion is checked."),
            Field("Notes", "Anything else a reader needs."),
        ),
    ),
}


def github_form(kind: IssueKind) -> str:
    """Return the GitHub issue form YAML of one kind, with its marker first."""
    body: list[dict[str, object]] = []
    if kind.guidance:
        body.append({"type": "markdown", "attributes": {"value": kind.guidance}})
    for field in kind.fields:
        attributes: dict[str, object] = {"label": field.label, "description": field.hint}
        if field.render:
            attributes["render"] = field.render
        if field.placeholder:
            attributes["placeholder"] = field.placeholder
        item: dict[str, object] = {"type": field.control, "attributes": attributes}
        if field.required:
            item["validations"] = {"required": True}
        body.append(item)
    if kind.checks:
        options = [{"label": check.label, "required": check.required} for check in kind.checks]
        body.append(
            {"type": "checkboxes", "attributes": {"label": "Checklist", "options": options}}
        )
    form = {"name": kind.name, "description": kind.description, "body": body}
    return f"{YAML_MARKER}\n" + yaml.safe_dump(form, sort_keys=False, allow_unicode=True, width=100)


def gitlab_mirror(kind: IssueKind) -> str:
    """Return the GitLab Markdown mirror of one kind's GitHub form."""
    lines = [MARKDOWN_MARKER, ""]
    if kind.guidance:
        lines += [f"<!-- {kind.guidance} -->", ""]
    for field in kind.fields:
        lines += [f"## {field.label}", "", f"<!-- {field.hint} -->", ""]
    if kind.checks:
        lines += ["## Checklist", ""]
        lines += [f"- [ ] {check.label}" for check in kind.checks]
        lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


def chooser_text(github_web: str) -> str:
    """Return the GitHub chooser that disables blank issues and links security and discussions."""
    base = github_web.rstrip("/")
    chooser = {
        "blank_issues_enabled": False,
        "contact_links": [
            {
                "name": "Report a security vulnerability",
                "url": f"{base}/security/advisories/new",
                "about": "Report a security problem privately, never in a public issue.",
            },
            {
                "name": "Discussions",
                "url": f"{base}/discussions",
                "about": "Ask a question or start a discussion.",
            },
        ],
    }
    return f"{YAML_MARKER}\n" + yaml.safe_dump(
        chooser, sort_keys=False, allow_unicode=True, width=100
    )


def _marked(text: str) -> bool:
    first = (without_mark(text) or "").split("\n", 1)[0].rstrip("\r")
    return first in (MARKDOWN_MARKER, YAML_MARKER)


def _forge_peers(release: Mapping[str, object]) -> frozenset[str]:
    publication = release.get("publication")
    peers = publication.get("peers") if isinstance(publication, dict) else None
    if not isinstance(peers, list):
        return frozenset()
    ids: set[str] = set()
    for peer in peers:
        if isinstance(peer, dict):
            ident = peer.get("id")
            if isinstance(ident, str) and ident in PATHS:
                ids.add(ident)
    return frozenset(ids)


def _github_web(root: Path, release: Mapping[str, object]) -> str:
    """Return the GitHub web URL of the github peer's remote, else the GitHub home page."""
    publication = release.get("publication")
    peers = publication.get("peers") if isinstance(publication, dict) else None
    remote = next(
        (
            str(peer.get("git_remote"))
            for peer in (peers if isinstance(peers, list) else [])
            if isinstance(peer, dict) and peer.get("id") == "github"
        ),
        "",
    )
    if not remote:
        return "https://github.com"
    try:
        done = subprocess.run(
            ["git", "-C", str(root), "remote", "get-url", "--", remote],
            capture_output=True,
            text=True,
            timeout=seconds("git"),
            check=False,
        )
    except OSError, subprocess.SubprocessError, UnicodeError:
        return "https://github.com"
    url = done.stdout.strip() if done.returncode == 0 else ""
    if url.startswith(_GITHUB_SCP):
        url = "https://github.com/" + url.split(":", 1)[-1]
    return _github_repo_url(url)


def _github_repo_url(url: str) -> str:
    """Return the repository URL of a clean github.com https URL, else the home page."""
    try:
        parts = urlsplit(url)
    except ValueError:
        return "https://github.com"
    segments = [part for part in parts.path.split("/") if part]
    clean = parts.scheme == "https" and parts.netloc == "github.com"
    if clean and not parts.query and not parts.fragment and len(segments) == 2:
        return f"https://github.com/{segments[0]}/{segments[1].removesuffix('.git')}"
    return "https://github.com"


def _choices(
    declared: Mapping[str, object] | None, binding: str
) -> tuple[dict[str, str], list[ParadigmGap]]:
    if declared is None:
        return {}, [ParadigmGap(OBLIGATION, binding, f"make {binding} valid TOML")]
    choices: dict[str, str] = {}
    gaps: list[ParadigmGap] = [
        ParadigmGap(
            OBLIGATION,
            f"{binding}:{key}",
            f"remove {key}; declare the template kinds under [templates]",
        )
        for key in declared
        if key != "templates"
    ]
    table = declared.get("templates")
    if table is None:
        return choices, gaps
    if not isinstance(table, dict):
        gaps.append(
            ParadigmGap(OBLIGATION, f"{binding}:templates", "declare [templates] as a table")
        )
        return choices, gaps
    for key, value in table.items():
        if key not in KINDS:
            gaps.append(
                ParadigmGap(
                    OBLIGATION,
                    f"{binding}:{key}",
                    f"remove {key}; the template kinds are {', '.join(KINDS)}",
                )
            )
        elif value not in CHOICES:
            gaps.append(
                ParadigmGap(
                    OBLIGATION,
                    f"{binding}:{key}",
                    f'set {key} to "default", "own" or "none"',
                )
            )
        else:
            choices[key] = str(value)
    return choices, gaps


def _unreadable_repair(path: str, error: OSError | UnicodeError) -> str:
    """Name the repair for a path that cannot be read as UTF-8 text, by the kind of refusal."""
    if isinstance(error, UnicodeError):
        return f"make {path} a UTF-8 text file, or remove it"
    return f"replace {path} with a regular file"


def _shipped_untracked(text: str | None, shipped: str, choice: str) -> bool:
    """Whether an untracked marked default already holds the shipped text a default expects."""
    return (
        choice == "default" and text is not None and _marked(text) and without_mark(text) == shipped
    )


def _file_gaps(
    root: Path,
    path: str,
    shipped: str,
    choice: str,
    kind: str | None,
    *,
    tracked: frozenset[str],
) -> Iterator[ParadigmGap]:
    try:
        text = carrier_text(root, path)
    except (OSError, UnicodeError) as error:
        yield ParadigmGap(OBLIGATION, path, _unreadable_repair(path, error))
        return
    if text is not None and not _marked(text):
        return  # The repository's own file: never overwritten, never reported.
    if path not in tracked and choice != "none":
        if _shipped_untracked(text, shipped, choice):
            yield ParadigmGap(OBLIGATION, path, f"track {path}; the shipped default is untracked")
            return
        text = None  # An untracked marked file is no tracked template.
    if choice == "own":
        return
    if choice == "none":
        if text is not None:
            yield ParadigmGap(
                OBLIGATION,
                path,
                f"remove {path}; it is a marked default and {kind} is none",
            )
        return
    if text is None:
        yield ParadigmGap(OBLIGATION, path, f"write the shipped default to {path}")
    elif without_mark(text) != shipped:
        yield ParadigmGap(OBLIGATION, path, f"restore the shipped default at {path}")


def template_gaps(
    paradigm: RepositoryParadigm,
    root: Path,
    tracked: frozenset[str],
    release: Mapping[str, object],
) -> Iterator[ParadigmGap]:
    """Report missing, altered or none-removed marked defaults for the repository's forges."""
    binding = paradigm.binding.path("templates")
    try:
        source = tracked_text(root, binding, tracked)
        if source is None and binding in tracked:
            source = carrier_text(root, binding)
    except (OSError, UnicodeError) as error:
        yield ParadigmGap(OBLIGATION, binding, _unreadable_repair(binding, error))
        return
    choices, gaps = _choices(toml_document(source), binding)
    yield from gaps
    forges = _forge_peers(release)
    for forge in ("github", "gitlab"):
        if forge not in forges:
            continue
        for kind, path in PATHS[forge].items():
            shipped = shipped_text(forge, kind)
            yield from _file_gaps(
                root, path, shipped, choices.get(kind, "default"), kind, tracked=tracked
            )
        if forge == "github":
            yield from _file_gaps(
                root,
                CHOOSER,
                chooser_text(_github_web(root, release)),
                "default",
                None,
                tracked=tracked,
            )


def shipped_text(forge: str, kind: str) -> str:
    if kind == "change":
        return _CHANGE
    if forge == "github":
        return github_form(ISSUE_KINDS[kind])
    return gitlab_mirror(ISSUE_KINDS[kind])


def shipped_for_path(root: Path, path: str, release: Mapping[str, object]) -> str | None:
    """Return the shipped default for one template path of this repository, or None."""
    if path == CHOOSER:
        return chooser_text(_github_web(root, release))
    for forge, paths in PATHS.items():
        for kind, candidate in paths.items():
            if candidate == path:
                return shipped_text(forge, kind)
    return None


def forge_template_handler(root: Path, tracked: frozenset[str] | None = None) -> Handler:
    """Return the repair handler: write the shipped default, or remove a marked none default."""

    def handle(paradigm: RepositoryParadigm, gap: ParadigmGap, text: str | None) -> Repair | None:
        path = gap.carrier.partition(":")[0]
        if path.startswith(f"{paradigm.binding.root}/"):
            return None
        if gap.repair.startswith("remove "):
            return (None, "") if text is not None and _marked(text) else None
        if not gap.repair.startswith(("restore ", "write ")):
            return None
        if text is not None and not _marked(text):
            return None
        release = _release_mapping(paradigm, root, tracked)
        shipped = shipped_for_path(root, path, release)
        return None if shipped is None else (shipped, "")

    return handle


def _release_mapping(
    paradigm: RepositoryParadigm, root: Path, tracked: frozenset[str] | None
) -> Mapping[str, object]:
    """Read the release binding as the report does: a tracked file, without its byte-order mark."""
    path = paradigm.binding.path("release")
    try:
        source = (
            tracked_text(root, path, tracked) if tracked is not None else carrier_text(root, path)
        )
    except OSError, UnicodeError:
        return {}
    return toml_document(without_mark(source)) or {}
