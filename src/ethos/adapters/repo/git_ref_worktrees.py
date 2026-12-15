"""Admission and synchronization of worktrees bound to mutated Git refs."""

from pathlib import Path

from ethos.adapters.repo.dirty.change_provenance import working_content_changed
from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_refusal import git_effect_diagnostic
from ethos.adapters.repo.worktree_effects import sync_worktree


def ref_worktree_paths(worktrees: list[dict[str, object]], branch: str) -> tuple[Path, ...]:
    """Return every present worktree bound to one ref."""
    return tuple(
        Path(str(item["path"]))
        for item in worktrees
        if item.get("branch") == branch and item.get("worktree_binding") in {"current", "linked"}
    )


def _worktree_content_gap(path: Path, previous: str) -> str:
    indexed_diff = run_git(path, "diff-index", "--cached", "--quiet", previous, "--", check=False)
    changed = working_content_changed(
        path,
        untracked_files="all",
        ignore_submodules=True,
    )
    if indexed_diff.returncode not in {0, 1} or changed is None:
        return "worktree_status_unreadable"
    if indexed_diff.returncode:
        return "worktree_index_mismatch"
    return "worktree_dirty" if changed else ""


def worktree_sync_gap(
    root: Path,
    *,
    paths: tuple[Path, ...],
    branch: str,
    ref_head: str,
    previous: str,
    head: str,
) -> str:
    """Return the first stale, dirty, or overwrite-risk worktree gap."""
    changed = run_git(
        root,
        "diff",
        "--no-ext-diff",
        "--name-only",
        "-z",
        previous,
        head,
        check=False,
        text=False,
        observation=True,
    )
    # Without a worktree there is nothing to compare, as for a release branch not yet created.
    if paths and changed.returncode:
        return "worktree_diff_unreadable"
    changed_paths = set(changed.stdout.split(b"\0")) - {b""}
    common_dir = git_common_dir(root)
    for path in paths:
        if (
            path.is_symlink()
            or not path.is_dir()
            or git_common_dir(path) != common_dir
            or run_git(path, "branch", "--show-current", observation=True).stdout.strip() != branch
            or current_tracked_head(path) != ref_head
        ):
            return "worktree_binding_stale"
        if content_gap := _worktree_content_gap(path, previous):
            return content_gap
        indexed = run_git(path, "ls-files", "-v", "-z", check=False, text=False)
        ignored = run_git(
            path,
            "ls-files",
            "--others",
            "--ignored",
            "--exclude-standard",
            "-z",
            check=False,
            text=False,
        )
        if indexed.returncode or ignored.returncode:
            return "worktree_status_unreadable"
        masked = set()
        for record in indexed.stdout.split(b"\0"):
            marker, separator, indexed_path = record.partition(b" ")
            if separator and indexed_path and (marker == b"S" or marker.islower()):
                masked.add(indexed_path)
        ignored_paths = set(ignored.stdout.split(b"\0")) - {b""}
        if changed_paths & masked or any(
            changed_path == ignored_path
            or changed_path.startswith(ignored_path.rstrip(b"/") + b"/")
            for changed_path in changed_paths
            for ignored_path in ignored_paths
        ):
            return "worktree_ignored_path_conflict"
    return ""


def worktree_index_gap(paths: tuple[Path, ...], previous: str, head: str) -> str:
    """Return the first linked index that names neither release object.

    After a ref moves, a linked worktree's index may still name `previous` (its sync has not run)
    or already name `head` (its sync has). Both are work the release can finish; a third object is
    a stale binding no sync may overwrite.
    """
    for path in paths:
        reads = [
            run_git(path, "diff-index", "--cached", "--quiet", object_id, "--", check=False)
            for object_id in (previous, head)
        ]
        if any(read.returncode not in {0, 1} for read in reads):
            return "worktree_status_unreadable"
        if all(read.returncode for read in reads):
            return "worktree_index_mismatch"
    return ""


def worktree_sync_pending(paths: tuple[Path, ...], head: str) -> str:
    """Name what one moved ref still owes its linked worktrees.

    An interrupted release moves its ref before the worktree sync runs: the symbolic HEAD already
    follows the ref while the index still names the previous object. Returns `pending` for such a
    worktree, `worktree_status_unreadable` when an index cannot be read, and the empty string when
    every index already names `head`.
    """
    for path in paths:
        indexed_diff = run_git(path, "diff-index", "--cached", "--quiet", head, "--", check=False)
        if indexed_diff.returncode not in {0, 1}:
            return "worktree_status_unreadable"
        if indexed_diff.returncode:
            return "pending"
    return ""


def sync_ref_worktrees(
    root: Path,
    paths: tuple[Path, ...],
    branch: str,
    head: str,
    previous: str,
) -> dict[str, object]:
    """Synchronize every pre-admitted clean worktree after one ref CAS."""
    outcomes = []
    for path in paths:
        gap = worktree_sync_gap(
            root, paths=(path,), branch=branch, ref_head=head, previous=previous, head=head
        )
        terminal_gap = (
            worktree_sync_gap(
                root, paths=(path,), branch=branch, ref_head=head, previous=head, head=head
            )
            if gap
            else ""
        )
        attestation = None
        error = ""
        if not gap or not terminal_gap:
            try:
                attestation = sync_worktree(
                    root,
                    path,
                    branch=branch,
                    previous=previous,
                    head=head,
                )
            except ValueError as exc:
                error = git_effect_diagnostic(exc)
        post_gap = (
            worktree_sync_gap(
                root, paths=(path,), branch=branch, ref_head=head, previous=head, head=head
            )
            if attestation
            else gap
        )
        outcomes.append(
            {
                "path": path.as_posix(),
                "state": "failed" if attestation is None or post_gap else "synced",
                "status": post_gap,
                "stderr": error or (terminal_gap if gap else ""),
                "attestation": attestation.model_dump(mode="json") if attestation else {},
            }
        )
    return {
        "worktree_sync": "failed" if any(x["state"] == "failed" for x in outcomes) else "synced",
        "worktrees": outcomes,
    }


def sync_linked_ref_worktree(
    root: Path,
    worktrees: list[dict[str, object]],
    branch: str,
    head: str,
    previous: str,
) -> dict[str, object]:
    """Synchronize all linked worktrees after their ref transaction."""
    if not branch:
        return {"mode": "independent", "worktree_sync": "not_enabled"}
    paths = ref_worktree_paths(worktrees, branch)
    result = {
        "mode": "accepted_ff",
        "branch": branch,
        "previous_head": previous,
        "head": head,
        "worktree_sync": "not_linked" if not paths else "synced",
        "worktrees": [],
    }
    return (
        result
        if not paths
        else {**result, **sync_ref_worktrees(root, paths, branch, head, previous)}
    )
