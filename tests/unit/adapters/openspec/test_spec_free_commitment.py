"""Spec-free Change acceptance compiles from the artifacts the schema declares."""

import hashlib
import shutil
from functools import partial
from typing import TYPE_CHECKING

import pytest

import ethos.adapters.openspec.commitment as compilation
from ethos.adapters.openspec.commitment import commitment_from_projection
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import write_active_commitment

if TYPE_CHECKING:
    from pathlib import Path


def _materialize_spec_free_change(root: Path, *, tasks: str) -> Path:
    """Reuse the native official carrier and select its supported spec-free mode."""
    write_active_commitment(root, change_id="dependency-refresh")
    change = root / "openspec/changes/dependency-refresh"
    shutil.rmtree(change / "specs")
    (change / ".openspec.yaml").write_text("schema: spec-driven\nskip_specs: true\n")
    (change / "tasks.md").write_text(tasks)
    return change


@pytest.mark.parametrize(
    ("complete", "spec_state"), [(True, "skipped"), (True, "done"), (False, "skipped")]
)
def test_official_spec_free_projection_compiles_minimal_commitment(*, complete, spec_state) -> None:
    projection = {
        "id": "dependency-refresh",
        "deltas": [
            {
                "spec": "BREAKING",
                "operation": "MODIFIED",
                "description": "lock the repository package to the stable release.",
            }
        ],
    }
    status = {
        "changeName": "dependency-refresh",
        "isComplete": complete,
        "artifacts": [
            {"id": "proposal", "status": "done", "requires": []},
            {"id": "specs", "status": spec_state, "requires": ["proposal"]},
            {"id": "design", "status": "done", "requires": ["proposal"]},
            {"id": "tasks", "status": "done", "requires": ["specs", "design"]},
        ],
    }
    artifact_digests = {
        name: hashlib.sha256(name.encode()).hexdigest()
        for name in ("metadata", "proposal", "design", "tasks")
    }

    compile_intent = partial(
        commitment_from_projection,
        "dependency-refresh",
        projection,
        status=status,
        artifact_digests=artifact_digests,
    )
    if not complete or spec_state != "skipped":
        with pytest.raises(ValueError, match="openspec_acceptance_missing"):
            compile_intent()
        return
    first, second = compile_intent(), compile_intent()
    assert first == second
    assert first.acceptance == (
        f"openspec:artifact:design:sha256:{artifact_digests['design']}",
        f"openspec:artifact:metadata:sha256:{artifact_digests['metadata']}",
        f"openspec:artifact:proposal:sha256:{artifact_digests['proposal']}",
        f"openspec:artifact:tasks:sha256:{artifact_digests['tasks']}",
        "openspec:change:dependency-refresh",
        "openspec:specs:skipped",
    )


def test_schema_declared_spec_free_projection_compiles_without_tasks() -> None:
    """A schema declaring no tasks compiles acceptance from the artifacts it declares."""
    projection = {"id": "planning-draft", "deltas": []}
    status = {
        "changeName": "planning-draft",
        "isComplete": True,
        "artifacts": [
            {"id": "proposal", "status": "done", "requires": []},
            {"id": "design", "status": "done", "requires": ["proposal"]},
        ],
    }
    digests = {
        name: hashlib.sha256(name.encode()).hexdigest()
        for name in ("metadata", "proposal", "design")
    }

    commitment = commitment_from_projection(
        "planning-draft",
        projection,
        status=status,
        artifact_digests=digests,
        spec_free_declared=True,
    )

    assert commitment.acceptance == (
        f"openspec:artifact:design:sha256:{digests['design']}",
        f"openspec:artifact:metadata:sha256:{digests['metadata']}",
        f"openspec:artifact:proposal:sha256:{digests['proposal']}",
        "openspec:change:planning-draft",
    )


@pytest.mark.parametrize("fault", ["incomplete", "not_done", "missing_digest", "no_artifacts"])
def test_schema_declared_spec_free_projection_fails_closed(*, fault: str) -> None:
    projection = {"id": "planning-draft", "deltas": []}
    artifacts = [
        {"id": "proposal", "status": "done", "requires": []},
        {"id": "design", "status": "done", "requires": ["proposal"]},
    ]
    digests = {
        name: hashlib.sha256(name.encode()).hexdigest()
        for name in ("metadata", "proposal", "design")
    }
    complete = True
    if fault == "incomplete":
        complete = False
    elif fault == "not_done":
        artifacts[1]["status"] = "ready"
    elif fault == "missing_digest":
        del digests["design"]
    elif fault == "no_artifacts":
        artifacts = []
        digests = {"metadata": hashlib.sha256(b"metadata").hexdigest()}
    status = {
        "changeName": "planning-draft",
        "isComplete": complete,
        "artifacts": artifacts,
    }

    with pytest.raises(ValueError, match="openspec_acceptance_missing"):
        commitment_from_projection(
            "planning-draft",
            projection,
            status=status,
            artifact_digests=digests,
            spec_free_declared=True,
        )


def test_schema_declared_spec_free_projection_requires_the_declaration() -> None:
    """A schema without a specs artifact compiles only with `skip_specs: true` declared."""
    projection = {"id": "planning-draft", "deltas": []}
    status = {
        "changeName": "planning-draft",
        "isComplete": True,
        "artifacts": [
            {"id": "proposal", "status": "done", "requires": []},
            {"id": "design", "status": "done", "requires": ["proposal"]},
        ],
    }
    digests = {
        name: hashlib.sha256(name.encode()).hexdigest()
        for name in ("metadata", "proposal", "design")
    }
    for declared in (False, None):
        with pytest.raises(ValueError, match="openspec_acceptance_missing"):
            commitment_from_projection(
                "planning-draft",
                projection,
                status=status,
                artifact_digests=digests,
                spec_free_declared=declared,
            )


def test_specs_artifact_done_and_malformed_ids_fail_closed() -> None:
    """A done specs artifact, the reserved metadata id and duplicate ids compile nothing."""
    projection = {"id": "planning-draft", "deltas": []}
    digests = {
        name: hashlib.sha256(name.encode()).hexdigest()
        for name in ("metadata", "proposal", "specs", "design")
    }
    cases = (
        [
            {"id": "proposal", "status": "done"},
            {"id": "specs", "status": "done"},
            {"id": "design", "status": "done"},
        ],
        [
            {"id": "proposal", "status": "done"},
            {"id": "proposal", "status": "done"},
            {"id": "design", "status": "done"},
        ],
        [
            {"id": "proposal", "status": "done"},
            {"id": "metadata", "status": "done"},
            {"id": "design", "status": "done"},
        ],
    )
    for artifacts in cases:
        status = {"changeName": "planning-draft", "isComplete": True, "artifacts": artifacts}
        with pytest.raises(ValueError, match="openspec_acceptance_missing"):
            commitment_from_projection(
                "planning-draft",
                projection,
                status=status,
                artifact_digests=digests,
                spec_free_declared=True,
            )


def test_spec_free_artifact_digests_follow_the_official_artifact_paths(
    tmp_path: Path,
) -> None:
    change = tmp_path / "openspec/changes/planning-draft"
    change.mkdir(parents=True)
    (change / ".openspec.yaml").write_text("schema: planning-draft\n")
    (change / "proposal.md").write_text("# proposal\n")
    (change / "design.md").write_text("# design\n")
    status = {
        "artifacts": [
            {"id": "proposal", "status": "done"},
            {"id": "design", "status": "done"},
        ],
        "artifactPaths": {
            "proposal": {"outputPath": "proposal.md"},
            "design": {"outputPath": "design.md"},
        },
    }

    digests = compilation.spec_free_artifact_digests(tmp_path, "planning-draft", status)

    assert digests == {
        "metadata": hashlib.sha256((change / ".openspec.yaml").read_bytes()).hexdigest(),
        "proposal": hashlib.sha256(b"# proposal\n").hexdigest(),
        "design": hashlib.sha256(b"# design\n").hexdigest(),
    }
    for output in ("../escape.md", "/absolute.md", "specs/**/*.md"):
        outside = dict(
            status,
            artifactPaths={
                "proposal": {"outputPath": "proposal.md"},
                "design": {"outputPath": output},
            },
        )
        assert compilation.spec_free_artifact_digests(tmp_path, "planning-draft", outside) == {}


def test_load_commitment_compiles_planned_spec_free_projection_before_tasks_complete(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tmp_path = init_git_repo(tmp_path / "repo")
    change_root = _materialize_spec_free_change(
        tmp_path, tasks="- [ ] Refresh and prove the package.\n"
    )

    monkeypatch.setattr(compilation, "openspec_profile_enabled", lambda *_a, **_k: True)
    calls: list[tuple[str, ...]] = []
    run_batch = compilation.openspec_cli.run_json_batch

    def observe(root, command, commands):
        calls.extend(commands)
        return run_batch(root, command, commands)

    monkeypatch.setattr(compilation.openspec_cli, "run_json_batch", observe)

    planned = compilation.load_openspec_commitment(tmp_path)

    assert planned.acceptance == (
        *(
            f"openspec:artifact:{kind}:sha256:"
            f"{hashlib.sha256((change_root / filename).read_bytes()).hexdigest()}"
            for kind, filename in (
                ("design", "design.md"),
                ("metadata", ".openspec.yaml"),
                ("proposal", "proposal.md"),
                ("tasks", "tasks.md"),
            )
        ),
        "openspec:change:dependency-refresh",
        "openspec:specs:skipped",
    )
    (change_root / "tasks.md").write_text(
        "- [x] Refresh and prove the package.\n", encoding="utf-8"
    )
    progressed = compilation.load_openspec_commitment(tmp_path)

    assert progressed == planned
    assert calls
    assert all(args[:2] != ("instructions", "apply") for args in calls)
    head = commit_fixture(tmp_path, "declare spec-free acceptance")
    assert (
        compilation.load_openspec_commitment(tmp_path, tree_ref=head, official_status={}) == planned
    )
    before = len(calls)
    with pytest.raises(ValueError, match="openspec_acceptance_missing"):
        compilation.load_openspec_commitment(
            tmp_path, change_id="dependency-refresh", official_status={}
        )
    assert not any(args[0] == "status" for args in calls[before:])


def test_load_commitment_compiles_a_schema_without_tasks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tmp_path = init_git_repo(tmp_path / "repo")
    write_active_commitment(tmp_path, change_id="planning-draft")
    change = tmp_path / "openspec/changes/planning-draft"
    shutil.rmtree(change / "specs")
    (change / "tasks.md").unlink()
    (change / ".openspec.yaml").write_text("schema: planning-draft\nskip_specs: true\n")
    schema = tmp_path / "openspec/schemas/planning-draft"
    (schema / "templates").mkdir(parents=True)
    (schema / "schema.yaml").write_text(
        "name: planning-draft\nversion: 1\ndescription: Planning draft.\n\nartifacts:\n"
        "  - id: proposal\n    generates: proposal.md\n    description: Draft proposal\n"
        "    template: proposal.md\n    instruction: Write the draft's proposal.\n"
        "    requires: []\n"
        "  - id: design\n    generates: design.md\n    description: Draft design\n"
        "    template: design.md\n    instruction: Write the draft's design.\n"
        "    requires:\n      - proposal\n"
    )
    for name in ("proposal.md", "design.md"):
        (schema / "templates" / name).write_text("# template\n")
    monkeypatch.setattr(compilation, "openspec_profile_enabled", lambda *_a, **_k: True)

    commitment = compilation.load_openspec_commitment(tmp_path, change_id="planning-draft")

    digests = {
        name: hashlib.sha256((change / filename).read_bytes()).hexdigest()
        for name, filename in (
            ("design", "design.md"),
            ("metadata", ".openspec.yaml"),
            ("proposal", "proposal.md"),
        )
    }
    assert commitment.acceptance == (
        *(f"openspec:artifact:{name}:sha256:{digests[name]}" for name in sorted(digests)),
        "openspec:change:planning-draft",
    )
    (change / ".openspec.yaml").write_text("schema: planning-draft\n")
    with pytest.raises(ValueError, match="openspec_acceptance_missing"):
        compilation.load_openspec_commitment(tmp_path, change_id="planning-draft")
