"""The layout rules that `pre-commit` admits on staged index blobs.

Each staged authored file meets the rule its owner applies later: a Markdown file the list rule, a
`canonical-text` file of the format policy the canonical layout, and a package marker an opening
docstring once that obligation is armed. A commit is refused for the bytes that the gates and the
paradigm would refuse.
"""

from typing import TYPE_CHECKING

from ethos.adapters.gates.native.inputs import paradigm_received_paths
from ethos.adapters.repo.hook.staged_size import index_blob_contents
from ethos.adapters.repo.hook.staged_size import staged_regular_entries
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.markdown_spacing import spacing_violations
from ethos.repository.paradigm.packages import PACKAGE_DOCSTRING
from ethos.repository.paradigm.packages import PACKAGE_MARKER
from ethos.repository.paradigm.packages import opens_with_docstring
from ethos.repository.paradigm.text_layout import text_layout_violation
from ethos.repository.policy.quality.format_selection import canonical_text_paths
from ethos.repository.policy.quality.format_selection import governing_policy

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


def check_staged_text(root: Path, *, index_env: Mapping[str, str] | None = None) -> None:
    """Refuse the first staged authored file whose index blob breaks its layout rule.

    The canonical-text rows come from the policy that governs the repository. A staged file under a
    record root that a profile declares is new or changed, so it is judged.
    """
    paradigm = load_repository_paradigm()
    entries = dict(staged_regular_entries(root, index_env))
    staged = tuple(path for path in entries if not path.startswith(paradigm.captured_roots))
    if not staged:
        return
    canonical = canonical_text_paths(staged, governing_policy(root))
    judged = _judged_staged(root, staged, canonical)
    blobs = index_blob_contents(
        root, [entries[path] for path, _markdown, _marker in judged], index_env
    )
    for (path, markdown, marker), blob in zip(judged, blobs, strict=True):
        message = f"pre_commit_text_unreadable:{path}"
        if blob is None:
            raise RuntimeError(message)
        try:
            text = blob.decode("utf-8")
        except UnicodeError as error:
            raise RuntimeError(message) from error
        if gap := _layout_gap(path, text, markdown=markdown, marker=marker):
            raise RuntimeError(gap)


def _judged_staged(
    root: Path, staged: tuple[str, ...], canonical: frozenset[str]
) -> list[tuple[str, bool, bool]]:
    """Each staged path a rule judges, with the two facts the judgment needs.

    A reporting obligation is the audit's to name; the hook refuses only an armed one.
    """
    paradigm = load_repository_paradigm()
    markers = paradigm.armed(PACKAGE_DOCSTRING)
    judged = []
    for path in sorted(set(staged) - paradigm_received_paths(root, staged)):
        markdown = path.endswith(".md")
        marker = markers and path.rpartition("/")[2] == PACKAGE_MARKER
        if markdown or marker or path in canonical:
            judged.append((path, markdown, marker))
    return judged


def _layout_gap(path: str, text: str, *, markdown: bool, marker: bool) -> str:
    """Name the first layout violation of one staged text, or return an empty string."""
    if markdown:
        violations = spacing_violations(text)
        return f"pre_commit_markdown_spacing:{path}:{min(violations) + 1}" if violations else ""
    if marker:
        return "" if opens_with_docstring(text) else f"pre_commit_package_docstring:{path}"
    line = text_layout_violation(text)
    return "" if line is None else f"pre_commit_text_layout:{path}:{line + 1}"
