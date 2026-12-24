"""Minimal signed-object fixtures for public publication behavior."""

import hashlib
import json
import os
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from ethos.adapters.mutation.publication.request import observe_remote_publication_effect
from ethos.adapters.repo.commit.creation import configured_signer_fingerprint
from ethos.adapters.repo.hook.protocol import execute_hook
from ethos.adapters.store.state.lease.lifecycle.transitions import acquire_lease
from ethos.adapters.store.state.schema import state_database
from tests.support.ethos_cli_runner import run_ethos
from tests.support.ethos_cli_runner import run_ethos_blocked
from tests.support.fixture_signer import PRINCIPAL
from tests.support.fixture_signer import configure_fixture_signer
from tests.support.governed_repository import adopt_and_commit
from tests.support.governed_repository import apply_accepted_closeout
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import commit_fixture_file
from tests.support.governed_repository import declare_fixture_documentation_proof
from tests.support.governed_repository import exact_lease
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import write_active_commitment
from tests.support.governed_repository import write_publication_topology
from tests.support.paradigm import LINKED_README
from tests.support.paradigm import MIT_GRANT
from tests.support.proof import seed_executed_proof

PROPOSAL = "terminal-convergence"
PROPOSAL_REF = f"refs/heads/proposal/{PROPOSAL}"
TAG_REF = "refs/tags/v1.2.3"


def pre_push_report(
    repo: Path, tag: str, remote_oid: str, *, ref: str = TAG_REF
) -> tuple[int, dict[str, Any]]:
    """Run native pre-push for one gitlab ref update and return its exit code and report."""
    stream = StringIO()
    with redirect_stderr(stream):
        code = execute_hook(
            repo,
            "pre-push",
            ("gitlab",),
            stdin=StringIO(f"{ref} {tag} {ref} {remote_oid}\n"),
        )
    output = stream.getvalue()
    return code, json.loads(output) if output else {}


def pre_push(repo: Path, tag: str, remote_oid: str) -> tuple[int, list[str]]:
    """Run native pre-push for one gitlab tag update and return its gaps."""
    code, report = pre_push_report(repo, tag, remote_oid)
    return code, report["required_gaps"] if report else []


def later_policy(*_args: object, **_kwargs: object) -> tuple[tuple[str, object], ...]:
    """Compile what a later runtime would: a policy no historical proof executed."""
    policy = SimpleNamespace(digest="0" * 64, nodes=(), gaps=())
    return (("full", policy), ("default", policy))


def publication_peers(repo: Path, root: Path, *refs: str, object_format: str = "sha1"):
    """Create two independent native peers with the caller's exact initial refs."""
    peers = {}
    for peer_id, remote in (("gitlab", "gitlab"), ("github", "github")):
        target = root / f"{peer_id}.git"
        git(root, "init", "--bare", f"--object-format={object_format}", str(target))
        git(repo, "remote", "add", remote, str(target))
        if refs:
            git(repo, "push", remote, *refs)
        peers[peer_id] = target
    return peers


def configure_signature_publication(candidate: Path) -> None:
    """Keep repair tests focused on signed Git effects, not synthetic script quality."""
    write_publication_topology(candidate)
    declare_fixture_documentation_proof(candidate, profile_id="signature-fixture")


def branch_publication_fixture(
    tmp_path: Path,
    *,
    source_branch: str = "candidate/dev",
    object_format: str = "sha1",
    proof: bool = True,
    accepted: bool = False,
    peer_ids: tuple[str, ...] = ("gitlab", "github"),
) -> tuple[Path, dict[str, Path], str]:
    repo = init_git_repo(tmp_path / "proposal-repo", object_format=object_format)
    adopt_and_commit(repo, docs_only=True)
    write_publication_topology(repo)
    if peer_ids == ("gitlab",):
        release = repo / ".ethos/release.toml"
        release.write_text(release.read_text().rsplit("[[publication.peers]]", 1)[0])
    baseline = commit_fixture(repo, "declare publication topology")
    configure_fixture_signer(repo, own=tmp_path)
    if accepted:
        git(repo, "checkout", "-b", "candidate/dev")
    (repo / "notes").mkdir(exist_ok=True)
    (repo / "notes/proposal.txt").write_text("signed proposal source\n", encoding="utf-8")
    head = commit_fixture(repo, "feat: sign proposal source")
    if proof or accepted:
        seed_executed_proof(repo, head)
    if accepted:
        apply_accepted_closeout(repo, baseline, head)
        repo = repo.parent / f"{repo.name}-accepted"
    elif source_branch != "dev":
        git(repo, "branch", source_branch, head)
        git(repo, "checkout", source_branch)
    remotes = publication_peers(repo, tmp_path, "HEAD:refs/heads/dev", object_format=object_format)
    return repo, remotes, head


def branch_publication(
    repo: Path, head: str | None, *args: str, blocked: bool = False, target_ref: str = PROPOSAL_REF
):
    command = ["publish", "--ref", target_ref, "--probe-remote", *args]
    if head is not None:
        command += ["--expect-head", head]
    runner = run_ethos_blocked if blocked or head is None else run_ethos
    return runner(*command, "--json", cwd=repo)


def apply_receipt(
    repo: Path,
    receipt: dict[str, object],
    head: str,
    *,
    blocked: bool = False,
    retire: bool = False,
):
    runner = run_ethos_blocked if blocked else run_ethos
    return runner(
        "publish",
        *(("--retire",) if retire else ()),
        "--receipt",
        str(receipt["path"]),
        "--receipt-sha256",
        str(receipt["sha256"]),
        "--apply",
        "--authorize",
        "--expect-head",
        head,
        "--json",
        cwd=repo,
    )


def proposal_ref(remote: Path) -> str:
    return git(remote, "for-each-ref", "--format=%(objectname)", PROPOSAL_REF)


def release_cli(repo: Path, head: str, old: str, *args: str, blocked: bool = False):
    """Invoke the public release surface with exact fixture coordinates."""
    runner = run_ethos_blocked if blocked else run_ethos
    return runner(
        "land",
        "--release",
        "--expect-head",
        head,
        "--release-head",
        old,
        *args,
        "--json",
        cwd=repo,
    )


def accepted_release_fixture(
    tmp_path: Path,
    object_format: str = "sha1",
    *,
    native_version: str = "VERSION",
    retired_source: bool = False,
    release_mirror: str = "independent",
    peer_text: str = "",
):
    repo = init_git_repo(tmp_path / "repo", object_format=object_format)
    adopt_and_commit(repo, release_mirror=release_mirror)
    old = git(repo, "rev-parse", "HEAD")
    git(repo, "branch", "main", old)
    git(repo, "checkout", "-b", "candidate/dev")
    # Keep an unsigned ancestor inside the old-release-to-accepted range.
    git(repo, "commit", "--allow-empty", "-m", "legacy accepted source")
    configure_fixture_signer(repo, own=tmp_path)
    release = repo / ".ethos/release.toml"
    release.write_text(
        '[protected_refs]\nbranches = ["main", "dev"]\ntags = ["v*"]\n\n' + release.read_text()
    )
    (repo / native_version).write_text(
        "1.2.3\n" if native_version == "VERSION" else '{"name":"sample","version":"1.2.3"}\n'
    )
    (repo / "CHANGELOG.md").write_text(
        "# Changelog\n\n## [Unreleased]\n\n## [1.2.3] - 2026-10-15\n\n"
        "### Fixed\n\n- Correct the native release source.\n"
    )
    (repo / "LICENSE").write_text(MIT_GRANT, encoding="utf-8")
    (repo / "README.md").write_text(LINKED_README, encoding="utf-8")
    if peer_text:
        (repo / "notes").mkdir(exist_ok=True)
        (repo / "notes/peer.txt").write_text(peer_text, encoding="utf-8")
    if retired_source:
        write_active_commitment(repo)
    head = commit_fixture(repo, "fix: accept native release source")
    source = repo
    if retired_source:
        source = tmp_path / "authoring"
        git(repo, "worktree", "add", "-b", "work/release", str(source), head)
        acquire_lease(
            state_database(repo),
            lease=exact_lease(branch="work/release", holder_ref=os.environ["ETHOS_ACTOR"]),
        )
    seed_executed_proof(source, head)
    apply_accepted_closeout(repo, old, head)
    accepted = repo.parent / f"{repo.name}-accepted"
    if retired_source:
        run_ethos(
            "lane",
            "retire",
            "landed",
            "--branch",
            "work/release",
            "--expect-head",
            head,
            "--authorize",
            "--apply",
            "--json",
            cwd=accepted,
        )
        assert not source.exists()
    main = tmp_path / "release"
    git(repo, "worktree", "add", str(main), "main")
    return accepted, main, old, head


def released_while_gitlab_was_away(tmp_path: Path) -> tuple[Path, dict[str, Path], str, str]:
    """Publish one release to github only, then advance accepted past it."""
    repo, _main, old, head = accepted_release_fixture(tmp_path, release_mirror="accepted_ff")
    assert release_cli(repo, head, head, "--apply", "--authorize")["verdict"] == "pass"
    peers = publication_peers(repo, tmp_path, f"{old}:refs/heads/main")
    gitlab = git(repo, "remote", "get-url", "gitlab")
    git(repo, "remote", "set-url", "gitlab", str(tmp_path / "unavailable-gitlab.git"))
    preview = branch_publication(repo, head, "--peer", "github", target_ref=TAG_REF)
    assert apply_receipt(repo, preview["data"]["request_receipt"], head)["state"] == "published"
    git(repo, "remote", "set-url", "gitlab", gitlab)
    candidate = tmp_path / "repo"
    (candidate / "notes").mkdir(exist_ok=True)
    (candidate / "notes/after-release.txt").write_text(
        "accepted after the release\n", encoding="utf-8"
    )
    accepted = commit_fixture(candidate, "fix: advance accepted after the release")
    seed_executed_proof(candidate, accepted)
    run_ethos(
        "land",
        "--closeout",
        "--apply",
        "--authorize",
        "--expect-head",
        head,
        "--candidate-head",
        accepted,
        "--json",
        cwd=repo,
    )
    assert git(repo, "rev-parse", "HEAD") == git(repo, "rev-parse", "dev") == accepted
    return repo, peers, head, accepted


def maintenance_release_fixture(tmp_path: Path, *, release_mirror: str = "independent"):
    """Start a native maintenance lane from a proved, now historical accepted base."""
    accepted, main, _old, base = accepted_release_fixture(
        tmp_path, retired_source=True, release_mirror=release_mirror
    )
    candidate = tmp_path / "repo"
    successor = commit_fixture_file(
        candidate,
        "notes/successor.txt",
        "current train continues\n",
        "fix: continue current accepted train",
    )
    seed_executed_proof(candidate, successor)
    run_ethos(
        "land",
        "--closeout",
        "--expect-head",
        base,
        "--candidate-head",
        successor,
        "--apply",
        "--authorize",
        "--json",
        cwd=accepted,
    )
    started = run_ethos(
        "lane",
        "start",
        "maintenance",
        "--base",
        base,
        "--holder-ref",
        os.environ["ETHOS_ACTOR"],
        "--apply",
        "--json",
        cwd=accepted,
    )
    assert started["verdict"] == "pass", started
    lane = Path(started["data"]["path"])
    changelog = lane / "CHANGELOG.md"
    changelog.write_text(
        changelog.read_text().replace(
            "## [1.2.3]",
            "## [1.2.4] - 2026-10-15\n\n### Fixed\n\n"
            "- Correct the historical maintenance release.\n\n## [1.2.3]",
            1,
        )
    )
    git(lane, "add", "CHANGELOG.md")
    head = commit_fixture_file(
        lane, "VERSION", "1.2.4\n", "fix: maintain historical accepted release"
    )
    seed_executed_proof(lane, head)
    return lane, main, base, head


def assert_signed_publication(repo: Path, peers: dict[str, Path], head: str, tag: str) -> None:
    """Consume the actual released tag; recheck trust before exact peer publication."""
    anchor = Path(git(repo, "config", "--path", "--get", "gpg.ssh.allowedSignersFile"))
    tree = git(repo, "rev-parse", "HEAD^{tree}")
    dry_run = branch_publication(repo, head, target_ref="refs/tags/v1.2.3")
    assert dry_run["data"]["remote_effect"]["source"] == {
        "kind": "annotated-tag",
        "object_oid": tag,
        "peeled_commit": head,
        "tree_oid": tree,
        "signature": {
            "verdict": "pass",
            "principal": PRINCIPAL,
            "fingerprint": configured_signer_fingerprint(repo),
            "trust_anchor_sha256": hashlib.sha256(anchor.read_bytes()).hexdigest(),
            "verifier": "git verify-tag",
            "verifier_version": git(repo, "version"),
        },
    }
    assert {
        report["commit_policy_admission"]["baseline_source"]
        for report in dry_run["data"]["push_admission"].values()
    } == {"accepted_effect"}
    receipt = dry_run["data"]["request_receipt"]
    trust = anchor.read_text(encoding="utf-8")
    for name, signing, gap in (
        ("lightweight", (), "not_annotated_tag:refs/tags/lightweight"),
        ("v1.2.3", None, "signature_untrusted:refs/tags/v1.2.3"),
    ):
        if signing is None:
            anchor.write_text("", encoding="utf-8")
        else:
            git(repo, "tag", *signing, name, head)
        ref = f"refs/tags/{name}"
        assert observe_remote_publication_effect(
            root=repo,
            source_ref=ref,
            target_refs=(ref,),
            remotes={"gitlab": "gitlab"},
            ref_admissions={},
        ) == (None, {}, (f"publication_source_{gap}",))
    blocked = apply_receipt(repo, receipt, head, blocked=True)
    assert blocked["required_gaps"] == ["commit_signature_untrusted"]
    assert all(
        git(peer, "for-each-ref", "--format=%(objectname)", "refs/tags/v1.2.3") == ""
        for peer in peers.values()
    )
    anchor.write_text(trust, encoding="utf-8")
    git(repo, "tag", "-s", "-m", "different version", "v9.9.9", head)
    wrong_version = branch_publication(repo, head, target_ref="refs/tags/v9.9.9", blocked=True)
    assert any("version" in gap for gap in wrong_version["required_gaps"]), wrong_version
    assert apply_receipt(repo, receipt, head)["state"] == "published"
    for peer in peers.values():
        assert git(peer, "rev-parse", "refs/tags/v1.2.3") == tag
        assert git(peer, "rev-parse", "refs/tags/v1.2.3^{}") == head
        assert git(peer, "rev-parse", "refs/tags/v1.2.3^{tree}") == tree
