"""Qualify exact index previews through native Git, intent and staged custody."""

import hashlib
import subprocess
from pathlib import Path

import pytest

import ethos.adapters.admission.index_prewrite as index_prewrite
import ethos.adapters.admission.prewrite as prewrite
import ethos.adapters.process as process_adapter
from ethos.adapters.openspec.selection import preserved_incoming_change_paths
from ethos.adapters.repo.git import GitExecutionError
from ethos.adapters.repo.git import run_git
from ethos.adapters.store.state.lease.projection import lease_rows
from ethos.adapters.store.state.schema import state_database
from tests.support.ethos_cli_runner import full_result
from tests.support.ethos_cli_runner import run_ethos_raw
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import prepared_work_lane
from tests.support.governed_repository import write_active_commitment

PATCH = (
    "diff --git a/module.py b/module.py\n--- a/module.py\n+++ b/module.py\n"
    "@@ -1 +1 @@\n-VALUE = 2\n+VALUE = 3\n"
)


@pytest.fixture
def mixed_lane(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    fixture = prepared_work_lane(tmp_path)
    root = fixture.worktree
    (root / "module.py").write_text("VALUE = 1\n", encoding="utf-8")
    (root / "unrelated.py").write_text("OTHER = 1\n", encoding="utf-8")
    (root / "outside/hidden.py").parent.mkdir()
    (root / "outside/hidden.py").write_text("HIDDEN = 1\n", encoding="utf-8")
    commit_fixture(root, "test: prepare index source")
    write_active_commitment(fixture.candidate, change_id="static-delivery")
    commit_fixture(fixture.candidate, "test: incoming intent")
    git(root, "merge", "--no-ff", "--no-commit", git(fixture.candidate, "rev-parse", "HEAD"))
    (root / "module.py").write_text("VALUE = 2\n", encoding="utf-8")
    (root / "unrelated.py").write_text("OTHER = 2\n", encoding="utf-8")
    git(root, "add", "module.py", "unrelated.py")
    (root / "module.py").write_text("VALUE = 99\n", encoding="utf-8")
    monkeypatch.setenv("ETHOS_CHANGE", "fixture-change")
    return root


def _index(root: Path) -> Path:
    return Path(git(root, "rev-parse", "--path-format=absolute", "--git-path", "index"))


def _snapshot(root: Path) -> tuple:
    index = _index(root)
    objects = Path(git(root, "rev-parse", "--path-format=absolute", "--git-path", "objects"))
    return (
        {p.name: p.read_bytes() for p in index.parent.glob("*index*") if p.is_file()},
        (root / "module.py").read_bytes(),
        git(root, "show-ref"),
        {p.relative_to(objects): p.read_bytes() for p in objects.rglob("*") if p.is_file()},
        lease_rows(state_database(root)),
    )


def _preview(root: Path, **kwargs) -> dict:
    return prewrite.prewrite_guard(
        root=root,
        paths=[root / "module.py"],
        editor_root=root,
        patch=PATCH,
        **{"target": "index", **kwargs},
    )


def test_public_index_preview_binds_prestate_and_preserves_mixed_content(
    mixed_lane: Path,
    tmp_path: Path,
) -> None:
    root = mixed_lane
    expected_tree = git(root, "write-tree")
    before = _snapshot(root)
    patch = tmp_path / "selection.patch"
    patch.write_text(PATCH, encoding="utf-8")
    result = run_ethos_raw(
        "lane",
        "prewrite",
        "module.py",
        "--target",
        "index",
        "--patch",
        str(patch),
        "--editor-root",
        str(root),
        "--require-editor-root",
        "--json",
        cwd=root,
    )
    assert result.returncode == 0, result.stderr or result.stdout
    report = full_result(result)["data"]
    state = report["request_binding"]["expected_state"]
    assert state["expected_index_tree"] == expected_tree
    assert state["index_tree"] != expected_tree
    assert state["index_preimage_sha256"] == hashlib.sha256(before[0]["index"]).hexdigest()
    assert state["patch_sha256"] == hashlib.sha256(PATCH.encode()).hexdigest()
    assert report["decision"]["reusable_authorization"] is False
    assert _snapshot(root) == before
    assert git(root, "show", ":unrelated.py") == "OTHER = 2"


@pytest.mark.parametrize("outcome", ["pass", "block", "exception"])
def test_candidate_custody_is_explicit_and_cleanup_covers_every_outcome(
    mixed_lane: Path,
    outcome: str,
) -> None:
    root, scratch, candidates = mixed_lane, [], []
    before = _snapshot(root)
    incoming = ("openspec/changes/static-delivery/tasks.md",)

    def evaluate(environment):
        scratch.append(Path(environment["GIT_INDEX_FILE"]).parent)
        tree = run_git(root, "write-tree", env=environment).stdout.strip()
        candidates.append(tree)
        assert run_git(root, "show", f"{tree}:module.py", env=environment).stdout == "VALUE = 3\n"
        assert (
            preserved_incoming_change_paths(root, incoming, tree_ref=tree, environment=environment)
            == incoming
        )
        assert preserved_incoming_change_paths(root, incoming, tree_ref=tree) == ()
        if outcome == "exception":
            message = "candidate reader unavailable"
            raise OSError(message)
        return {"verdict": outcome, "index_tree": tree}

    report = index_prewrite.index_patch_prewrite(root, [root / "module.py"], PATCH, evaluate)
    assert report["verdict"] == ("unknown" if outcome == "exception" else outcome)
    assert _snapshot(root) == before
    assert all(not path.exists() for path in scratch)
    assert all(run_git(root, "cat-file", "-e", tree, check=False).returncode for tree in candidates)


@pytest.mark.parametrize(
    ("condition", "verdict", "gap"),
    [
        ("locked", "unknown", "prewrite_index_locked"),
        ("split", "unknown", "prewrite_index_split_index_unavailable"),
        ("missing", "unknown", "prewrite_index_observation_unavailable"),
        ("conflicted", "unknown", "prewrite_index_prestate_unavailable"),
        ("scope", "block", "prewrite_patch_paths_mismatch"),
        ("preimage", "block", "prewrite_patch_preimage_mismatch"),
        ("patch", "block", "prewrite_index_patch_required"),
        ("editor", "block", "editor_root_mismatch"),
        ("foreign", "block", "lease_holder_mismatch"),
    ],
)
def test_refusals_leave_real_state_untouched(
    mixed_lane: Path,
    monkeypatch: pytest.MonkeyPatch,
    condition: str,
    verdict: str,
    gap: str,
) -> None:
    root, patch, paths, editor = mixed_lane, PATCH, [mixed_lane / "module.py"], mixed_lane
    if condition == "locked":
        Path(str(_index(root)) + ".lock").write_bytes(b"writer")
    elif condition == "split":
        git(root, "update-index", "--split-index")
        assert git(root, "rev-parse", "--shared-index-path")
    elif condition == "missing":
        _index(root).unlink()
    elif condition == "conflicted":
        blob = git(root, "rev-parse", "HEAD:module.py")
        run_git(
            root,
            "update-index",
            "--index-info",
            stdin=f"0 {'0' * 40}\tmodule.py\n100644 {blob} 1\tmodule.py\n",
        )
    elif condition == "scope":
        paths = [root / "unrelated.py"]
    elif condition in {"preimage", "patch"}:
        patch = PATCH.replace("VALUE = 2", "VALUE = 4") if condition == "preimage" else ""
    elif condition == "editor":
        editor = root.parent
    else:
        monkeypatch.setenv("ETHOS_ACTOR", "agent:foreign")
    before = _snapshot(root)
    report = prewrite.prewrite_guard(
        root=root, paths=paths, editor_root=editor, patch=patch, target="index"
    )
    assert report["verdict"] == verdict, report
    assert any(item.startswith(gap) for item in report["required_gaps"])
    assert _snapshot(root) == before


@pytest.mark.parametrize("coordinate", ["index", "head", "lease"])
def test_in_preview_drift_refuses_without_restoring_the_concurrent_writer(
    mixed_lane: Path,
    monkeypatch: pytest.MonkeyPatch,
    coordinate: str,
) -> None:
    root, concurrent = mixed_lane, []
    original = prewrite.staged_artifact_admission

    def observe(repo, baseline, *, index_env):
        result = original(repo, baseline, index_env=index_env)
        if coordinate == "index":
            (root / "unrelated.py").write_text("OTHER = 7\n", encoding="utf-8")
            git(root, "add", "unrelated.py")
        elif coordinate == "head":
            git(root, "commit", "-m", "test: concurrent writer")
        else:
            monkeypatch.setenv("ETHOS_ACTOR", "agent:foreign")
        concurrent.append(_snapshot(root))
        return result

    monkeypatch.setattr(prewrite, "staged_artifact_admission", observe)
    report = _preview(root)
    assert report["verdict"] == report["decision"]["verdict"] == "block", report
    assert report["required_gaps"] == report["decision"]["required_gaps"]
    if coordinate != "lease":
        assert f"prewrite_index_{coordinate}_changed_during_admission" in report["required_gaps"]
    assert _snapshot(root) == concurrent[0]


@pytest.mark.parametrize("form", ["default", "sparse", "rename", "symlink"])
def test_native_index_forms_keep_worktree_selection_separate(mixed_lane: Path, form: str) -> None:
    root, patch, paths = mixed_lane, PATCH, [mixed_lane / "module.py"]
    if form == "sparse":
        git(root, "sparse-checkout", "set", "--cone", "--sparse-index", "openspec", ".ethos")
        assert "040000" in git(root, "ls-files", "--sparse", "--stage")
    elif form == "rename":
        patch = (
            "diff --git a/module.py b/src/moved.py\nsimilarity index 100%\n"
            "rename from module.py\nrename to src/moved.py\n"
        )
        paths.append(root / "src/moved.py")
    elif form == "symlink":
        source = root / "module.py"
        source.unlink()
        source.symlink_to(root / "unrelated.py")
    before = _snapshot(root)
    report = prewrite.prewrite_guard(
        root=root,
        paths=paths,
        editor_root=root,
        patch=patch,
        target="worktree" if form == "default" else "index",
    )
    assert report["verdict"] == ("block" if form == "default" else "pass"), report
    assert _snapshot(root) == before


def test_text_after_an_entry_names_no_path_of_the_request(mixed_lane: Path) -> None:
    """Git ends an entry's header at the first other line; the scope is the path Git names."""
    root = mixed_lane
    patch = (
        "diff --git a/fresh.py b/fresh.py\nnew file mode 100644\n\n--- a/module.py\n+++ /dev/null\n"
    )
    before = _snapshot(root)
    report = prewrite.prewrite_guard(
        root=root, paths=[root / "module.py"], editor_root=root, patch=patch, target="index"
    )
    assert report["verdict"] == "block", report
    assert "prewrite_patch_paths_mismatch" in report["required_gaps"]
    assert _snapshot(root) == before


def test_a_path_that_git_changes_beyond_the_reading_of_the_text_is_refused(
    mixed_lane: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The request is held against the candidate index, whatever the reader made of the text."""
    root = mixed_lane
    patch = (
        "diff --git a/module.py b/src/moved.py\nsimilarity index 100%\n"
        "rename from module.py\nrename to src/moved.py\n"
    )
    target = {"old_path": "src/moved.py", "path": "src/moved.py", "reported": "src/moved.py"}
    monkeypatch.setattr(
        index_prewrite, "unified_patch_changes", lambda _root, _patch: ([target], "")
    )
    before = _snapshot(root)
    report = prewrite.prewrite_guard(
        root=root, paths=[root / "src/moved.py"], editor_root=root, patch=patch, target="index"
    )
    assert report["verdict"] == "block", report
    assert "prewrite_patch_paths_mismatch" in report["required_gaps"]
    assert _snapshot(root) == before


_EMPTIED = "@@ -1 +0,0 @@\n-VALUE = 2\n"


@pytest.mark.parametrize(
    ("hunk", "held", "gap"),
    [
        (_EMPTIED, "", ""),
        ("@@ -1 +1 @@\n-VALUE = 2\n+KEPT = 1\n", "", "prewrite_patch_paths_mismatch"),
        (_EMPTIED, "dev/null", "prewrite_patch_paths_mismatch"),
        (_EMPTIED, "dev", "prewrite_patch_preimage_mismatch"),
    ],
    ids=["emptied", "content-at-the-null-path", "a-file-at-the-null-path", "a-file-above-it"],
)
def test_a_deletion_without_its_mode_line_reads_as_on_the_worktree_target(
    mixed_lane: Path, hunk: str, held: str, gap: str
) -> None:
    """Git's empty file at the null path is let be on both targets; anything else is refused."""
    root = mixed_lane
    if held:
        (root / held).parent.mkdir(exist_ok=True)
        (root / held).write_text("held\n", encoding="utf-8")
        git(root, "add", held)
    patch = "diff --git a/module.py b/module.py\n--- a/module.py\n+++ /dev/null\n" + hunk
    report = prewrite.prewrite_guard(
        root=root, paths=[root / "module.py"], editor_root=root, patch=patch, target="index"
    )
    assert report["verdict"] == ("block" if gap else "pass"), report
    assert report.get("required_gaps", [])[:1] == ([gap] if gap else [])


def test_an_intent_to_add_beside_the_patch_is_no_path_of_it(mixed_lane: Path) -> None:
    """A tree leaves out an entry that is only an intent to add, so the request stands."""
    root = mixed_lane
    (root / "later.py").write_text("LATER = 1\n", encoding="utf-8")
    git(root, "add", "--intent-to-add", "later.py")
    report = prewrite.prewrite_guard(
        root=root, paths=[root / "module.py"], editor_root=root, patch=PATCH, target="index"
    )
    assert "prewrite_patch_paths_mismatch" not in report.get("required_gaps", [])
    assert report["verdict"] == "pass", report


def test_a_tracked_write_on_a_protected_branch_is_refused(tmp_path: Path) -> None:
    """A protected branch admits no tracked write, and the gap is named once."""
    root = init_git_repo(tmp_path / "repo")
    git(root, "branch", "-m", "main")
    report = prewrite.prewrite_guard(root=root, paths=[root / "AGENTS.md"])
    assert report["verdict"] == "block", report
    assert report["required_gaps"].count("protected_lane_prewrite_blocked") == 1, report


def _signalling(marker: str):
    """End the Git call whose argv holds `marker` by SIGABRT; every other call runs natively."""
    native = process_adapter.run_command

    def run(root: Path, command: tuple[str, ...], **kwargs: object):
        if marker in command:
            completed = subprocess.CompletedProcess(
                command, -6, "" if kwargs.get("text", True) else b"", "Assertion failed"
            )
            if kwargs.get("check"):
                completed.check_returncode()
            return completed
        return native(root, command, **kwargs)

    return run


@pytest.mark.parametrize("marker", ["--cached", "--numstat"])
def test_a_signalled_index_prewrite_leaves_the_decision_unknown(
    mixed_lane: Path, monkeypatch: pytest.MonkeyPatch, marker: str
) -> None:
    """A signal in the patch reading or the candidate apply is no patch refusal."""
    root = mixed_lane
    before = _snapshot(root)
    monkeypatch.setattr(process_adapter, "run_command", _signalling(marker))
    with pytest.raises(GitExecutionError, match="git_process_signaled") as failure:
        index_prewrite.index_patch_prewrite(
            root, [root / "module.py"], PATCH, lambda _environment: {"verdict": "pass"}
        )
    assert failure.value.outcome.verdict == "unknown"
    assert _snapshot(root) == before
