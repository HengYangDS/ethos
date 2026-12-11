"""Real proof execution must describe the checkout and index actually checked."""

import json
import subprocess
import sys
import tomllib
from datetime import UTC
from datetime import datetime
from pathlib import Path

import pytest
import tomli_w

import ethos.adapters.repo.worktree_postimage as source_owner
import ethos.application.proof.operation as proof_operation
import tests
from ethos.adapters.mutation.proof import assert_proof_execution_source
from ethos.adapters.mutation.proof import issue_proof_attestation
from ethos.adapters.mutation.proof import persist_proof_attestation
from ethos.adapters.mutation.proof import proof_gaps
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.attestation_set import record_attestations
from ethos.contracts.plan import compile_plan
from ethos.contracts.semantic import Commitment
from ethos.contracts.semantic import Facts
from ethos.result import expand_result
from tests.support.ethos_cli_runner import run_ethos_raw
from tests.support.governed_repository import adopt_and_commit
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.proof import conformant_proof_checks
from tests.support.proof import current_proof_plan
from tests.support.proof import declare_native_proof_checks
from tests.support.proof import declare_quality_profile
from tests.support.proof import issue_conformant_proof
from tests.support.proof import proof_carrying_plan

_PROGRAM = """
from pathlib import Path
import os
import subprocess

mode = os.environ.get('ETHOS_SOURCE_PROBE', '')
source = Path('README.md')
marker = Path('build/ran')
marker.parent.mkdir(exist_ok=True)
marker.write_text('executed')
if mode == 'tracked':
    source.write_text('# different source\\n')
elif mode == 'deleted':
    source.unlink()
elif mode == 'index':
    original = source.read_bytes()
    source.write_text('# indexed only\\n')
    subprocess.run(['git', 'add', 'README.md'], check=True)
    source.write_bytes(original)
elif mode == 'policy':
    policy = Path('.ethos/profile.toml')
    policy.write_text(policy.read_text() + '\\n# changed during checks\\n')
elif mode == 'untracked':
    Path('new-source.py').write_text('changed = True\\n')
"""


@pytest.fixture
def proof_repository(tmp_path: Path) -> Path:
    """Declare actual native gates, with no mock proof or policy semantics."""
    repo = init_git_repo(tmp_path / "repo")
    adopt_and_commit(repo)
    (repo / ".gitignore").write_text("build/\n")
    declare_native_proof_checks(repo, test=_PROGRAM, typecheck="print('static green')")
    commit_fixture(repo, "ci: declare real proof gates")
    return repo


def _execute(root: Path, head: str, *, host: bool = False):
    """Run the same exact full-proof protocol on either observation plane."""
    return run_ethos_raw(
        "prove",
        *(("--host",) if host else ()),
        "--full",
        "--execute",
        "--expect-head",
        head,
        "--json",
        cwd=root,
    )


@pytest.mark.parametrize("host", [False, True])
@pytest.mark.parametrize("mode", ["tracked", "deleted", "index", "policy", "untracked"])
def test_public_proof_rejects_source_changes_during_successful_gates(
    proof_repository: Path, monkeypatch: pytest.MonkeyPatch, mode: str, *, host: bool
) -> None:
    """A zero-exit gate cannot authorize another source or silently undo drift."""
    root = proof_repository
    head = git(root, "rev-parse", "HEAD")
    before = read_attestation_set(root)
    monkeypatch.setenv("ETHOS_SOURCE_PROBE", mode)

    completed = _execute(root, head, host=host)
    payload = json.loads(completed.stdout)

    assert (root / "build/ran").read_text() == "executed"
    assert git(root, "rev-parse", "HEAD") == head
    assert git(root, "status", "--porcelain=v1")
    assert payload["verdict"] != "pass", payload
    assert "proof_execution_source" in json.dumps(payload)
    if host:
        evidence = expand_result(payload)["data"]
        assert not evidence["attestation"]
    else:
        descriptor = payload["data"]["artifact_reference"]
        store = Path(git(root, "rev-parse", "--git-common-dir"))
        store = store if store.is_absolute() else root / store
        evidence = json.loads((store / "ethos" / descriptor["path"]).read_text())
    checks = {check["action_id"]: check for check in evidence["checks"]}
    assert {"sample-tests", "sample-static"} <= checks.keys()
    assert all(checks[name]["exit_code"] == 0 for name in ("sample-tests", "sample-static"))
    assert read_attestation_set(root) == before


@pytest.mark.parametrize("host", [False, True])
@pytest.mark.parametrize("kind", ["tracked", "index", "untracked"])
def test_dirty_source_is_refused_before_exact_commit_execution(
    proof_repository: Path, kind: str, *, host: bool
) -> None:
    """Exploratory content does not get silently attributed to the committed HEAD."""
    root = proof_repository
    head = git(root, "rev-parse", "HEAD")
    if kind == "untracked":
        (root / "new.py").write_text("value = 2\n")
    else:
        (root / "README.md").write_text("# dirty\n")
        if kind == "index":
            git(root, "add", "README.md")
    before = git(root, "status", "--porcelain=v1")
    completed = _execute(root, head, host=host)
    payload = json.loads(completed.stdout)
    assert payload["verdict"] != "pass", payload
    assert not (root / "build/ran").exists()
    assert git(root, "status", "--porcelain=v1") == before


@pytest.mark.parametrize("host", [False, True])
def test_clean_source_and_ignored_outputs_allow_exact_commit_proof(
    proof_repository: Path, *, host: bool
) -> None:
    """Output ownership, not blanket filesystem immutability, defines source scope."""
    root = proof_repository
    head = git(root, "rev-parse", "HEAD")
    completed = _execute(root, head, host=host)
    payload = json.loads(completed.stdout)
    assert payload["verdict"] == "pass", payload
    assert completed.returncode == 0
    assert (root / "build/ran").is_file()
    assert not git(root, "status", "--porcelain=v1")
    attestation = expand_result(payload)["data"]["attestation"]
    assert not attestation if host else attestation["subject"] == f"git:commit:{head}"


@pytest.mark.parametrize("boundary", ["issuance", "selection"])
def test_direct_proof_boundary_rechecks_current_source(
    proof_repository: Path, boundary: str
) -> None:
    """SDK callers cannot evade source admission by avoiding the public CLI."""
    root = proof_repository
    head = git(root, "rev-parse", "HEAD")
    plan = current_proof_plan(root, expected_head=head)
    payload = {
        "plan": plan,
        "checks": conformant_proof_checks(plan),
        "verdict": "pass",
        "issuer": "agent:test:source-binding",
        "scope": "repository",
        "boundary": "repository",
    }
    proof = issue_proof_attestation(root, payload) if boundary == "selection" else None
    before = read_attestation_set(root)
    (root / "README.md").write_text("# changed after planning\n")
    if proof is None:
        with pytest.raises(ValueError, match="proof_execution_source_changed"):
            issue_proof_attestation(root, payload)
    else:
        with pytest.raises(ValueError, match="proof_execution_source_changed"):
            persist_proof_attestation(root, proof)
    assert read_attestation_set(root) == before
    assert (root / "README.md").read_text() == "# changed after planning\n"


def test_plan_level_source_drift_names_both_commits_and_the_interpreter(
    proof_repository: Path,
) -> None:
    """A refusal before any gate says which commit was required and which one answered."""
    root = proof_repository
    head = git(root, "rev-parse", "HEAD")
    plan = current_proof_plan(root, expected_head=head)
    (root / "README.md").write_text("# moved after planning\n")
    with pytest.raises(ValueError, match="proof_execution_source_changed") as refused:
        assert_proof_execution_source(root, plan)
    observation = refused.value.observation
    assert observation["required_source_commit"] == head
    assert len(observation["running_source_commit"]) == 40
    assert observation["running_source_commit"] != head
    assert observation["interpreter"] == sys.executable
    assert observation["required_gaps"] == ["proof_execution_source_changed"]


def test_historical_proof_without_source_binding_is_not_new_proof(proof_repository: Path) -> None:
    """Rehashing a plan without observed source cannot preserve its proof claim."""
    root = proof_repository
    head = git(root, "rev-parse", "HEAD")
    plan = current_proof_plan(root, expected_head=head)
    proof = issue_conformant_proof(root, head, plan=plan)
    values = dict(plan.facts["values"])
    del values["execution_source"]
    historical = compile_plan(
        Commitment.model_validate(dict(plan.commitment)) if plan.commitment else None,
        Facts.model_validate(plan.facts | {"observed_at": datetime.now(UTC), "values": values}),
        plan.nodes,
        policy=dict(plan.policy),
        prior_attestations=dict(plan.prior_attestations),
    )
    old = proof_carrying_plan(proof, historical)
    with pytest.raises(ValueError, match="proof_execution_source_binding_missing"):
        persist_proof_attestation(root, old)
    record_attestations(root, (old,))
    assert "proof_execution_source_binding_missing" in proof_gaps(root, head)
    assert read_attestation_set(root)[1] == (old,)


def test_unavailable_native_source_observation_cannot_issue_proof(
    proof_repository: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Transport failure remains a precise source observation gap, not a traceback."""
    root = proof_repository
    head = git(root, "rev-parse", "HEAD")
    plan = current_proof_plan(root, expected_head=head)
    original = source_owner.run_git

    def unavailable(directory, *args, **kwargs):
        if args[:2] == ("diff", "--cached"):
            raise subprocess.CalledProcessError(128, ["git", *args], stderr="index unreadable")
        return original(directory, *args, **kwargs)

    monkeypatch.setattr(source_owner, "run_git", unavailable)
    with pytest.raises(ValueError, match="proof_execution_source_unavailable"):
        issue_conformant_proof(root, head, plan=plan)


def test_public_proof_preserves_source_drift_between_issuance_and_selection(
    proof_repository: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Late source drift emits one failed result, without selecting or retrying proof."""
    root = proof_repository
    head = git(root, "rev-parse", "HEAD")
    before = read_attestation_set(root)
    original = proof_operation.persist_proof_attestation
    attempts = []

    def drift(directory, proof):
        attempts.append(proof.id)
        (root / "README.md").write_text("# changed at selection\n")
        return original(directory, proof)

    monkeypatch.setattr(proof_operation, "persist_proof_attestation", drift)
    completed = _execute(root, head)
    payload = json.loads(completed.stdout)
    assert payload["verdict"] == "block"
    assert "proof_execution_source_changed" in payload["required_gaps"]
    assert payload["data"]["artifact_reference"]["sha256"]
    assert len(attempts) == 1
    assert read_attestation_set(root) == before
    assert (root / "README.md").read_text() == "# changed at selection\n"


@pytest.mark.parametrize("failure", [False, True])
def test_public_proof_preserves_native_failure_and_skipped_dependants(
    tmp_path: Path, *, failure: bool
) -> None:
    """A failed native prerequisite retains its evidence; skipped work is not a pass."""
    repo = init_git_repo(tmp_path / "adopter")
    adopt_and_commit(repo)
    declare_quality_profile(repo)
    fixture = Path(tests.__file__).resolve().parent / "fixtures" / "quality-sample"
    for name in ("pyproject.toml", "uv.lock"):
        (repo / name).write_bytes((fixture / name).read_bytes())
    (repo / ".gitignore").write_text(".venv/\n__pycache__/\nbuild/\n")
    source = repo / "src/sample/__init__.py"
    source.parent.mkdir(parents=True)
    head = '"""Sample package."""\n\n' + ("import math\n\n\n" if failure else "\n")
    source.write_text(head + "def answer() -> int:\n    return 42\n")
    test = repo / "tests/test_sample.py"
    test.parent.mkdir()
    test.write_text(
        "from sample import answer\n\n\ndef test_answer() -> None:\n    assert answer() == 42\n"
    )
    profile = repo / ".ethos/profile.toml"
    declaration = tomllib.loads(profile.read_text())
    declaration["proof"]["gates"][0]["depends_on"] = ["static"]
    profile.write_text(tomli_w.dumps(declaration))
    head = commit_fixture(
        repo, "build: declare a native quality dependency", format_paths=(".ethos/profile.toml",)
    )
    before = read_attestation_set(repo)

    completed = _execute(repo, head)
    payload = json.loads(completed.stdout)
    if not failure:
        assert payload["verdict"] == "pass", payload
        assert payload["required_gaps"] == []
        return
    assert payload["verdict"] == "block", payload
    assert "gate_failed:static" in payload["required_gaps"], payload
    descriptor = payload["data"]["artifact_reference"]
    store = Path(git(repo, "rev-parse", "--git-common-dir"))
    store = store if store.is_absolute() else repo / store
    evidence = json.loads((store / "ethos" / descriptor["path"]).read_text())
    assert evidence["head"] == head
    checks = {check["action_id"]: check for check in evidence["checks"]}
    assert checks["static"]["verdict"] == "block"
    static = json.loads(checks["static"]["stdout"])["providers"][0]["report"]
    assert static["verdict"] == "block"
    assert "quality_static_diagnostics" in static["required_gaps"]
    assert "F401" in json.dumps(static)
    assert checks["behavior"]["exit_code"] is None
    assert "dependency" in json.dumps(checks["behavior"]["diagnostics"])
    assert payload["data"]["proof_attestation_selected"] is False
    summaries = payload["data"].get("checks") or payload.get("bound", {}).get("failing", [])
    static_summary = next(item for item in summaries if item["action_id"] == "static")
    carried = static_summary.get("failure_output") or static_summary
    assert carried.get("lines") or carried.get("output"), static_summary
    assert read_attestation_set(repo) == before
