"""Native accepted release selection preserves source, trust and exact ref effects."""

import json
import subprocess
from contextlib import redirect_stderr
from functools import partial
from io import StringIO
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Any
from unittest.mock import Mock

import pytest
from filelock import FileLock

import ethos.adapters.mutation.accepted.release as release_owner
import ethos.adapters.repo.commit.creation as signing_owner
import ethos.adapters.repo.git_effect_attestation as effect_attestation
import ethos.adapters.repo.git_effects as git_effects
import ethos.adapters.repo.git_ref_worktrees as ref_worktrees
import ethos.adapters.repo.release as release_source
from ethos.adapters.admission.git_admission import ref_move_admission_report
from ethos.adapters.admission.publication import push_admission_report
from ethos.adapters.mutation.proof import proof_gaps
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.hook.protocol import execute_hook
from ethos.adapters.repo.release import release_ref_subject
from tests.support.ethos_cli_runner import run_ethos_blocked
from tests.support.governed_repository import commit_fixture_file
from tests.support.governed_repository import git
from tests.support.governed_repository import write_release_mirror
from tests.support.proof import seed_executed_proof
from tests.support.subprocesses import kill_after_marker
from tests.unit.cli.land.publication.support import accepted_release_fixture
from tests.unit.cli.land.publication.support import apply_receipt
from tests.unit.cli.land.publication.support import assert_signed_publication
from tests.unit.cli.land.publication.support import branch_publication
from tests.unit.cli.land.publication.support import publication_peers
from tests.unit.cli.land.publication.support import release_cli

if TYPE_CHECKING:
    from ethos.contracts.semantic import Attestation


def _pre_push(repo: Path, line: str, remote: str = "gitlab") -> tuple[int, str]:
    """Run the native pre-push hook on one ref line; return its exit code and its report."""
    stream = StringIO()
    with redirect_stderr(stream):
        code = execute_hook(repo, "pre-push", (remote,), stdin=StringIO(f"{line}\n"))
    return code, stream.getvalue()


def test_native_pre_push_rejects_peeled_commit_as_release_tag(tmp_path: Path) -> None:
    """A signed commit cannot masquerade as the signed annotated tag object."""
    repo, _main, _old, head = accepted_release_fixture(tmp_path)
    publication_peers(repo, tmp_path)
    zero = "0" * len(head)
    code, report = _pre_push(repo, f"refs/heads/dev {head} refs/tags/v1.2.3 {zero}")
    assert code == 1
    assert "release_tag_source_untrusted" in json.loads(report)["required_gaps"]


def test_native_pre_push_preserves_signed_tag_noop_and_immutability(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A real release tag is eligible, but cannot replace a different peer tag."""
    repo, _main, old, head = accepted_release_fixture(tmp_path)
    publication_peers(repo, tmp_path)
    applied = release_cli(repo, head, old, "--apply", "--authorize")
    assert applied["verdict"] == "pass", applied
    tag = git(repo, "rev-parse", "refs/tags/v1.2.3")
    zero = "0" * len(head)
    observed = Mock(wraps=release_source.accepted_release_source)
    monkeypatch.setattr(release_source, "accepted_release_source", observed)
    assert release_ref_subject(repo, ref="refs/tags/v1.2.3", old=zero, new=tag) == head
    assert observed.call_count == 1
    for remote_oid in (zero, tag):
        assert _pre_push(repo, f"refs/tags/v1.2.3 {tag} refs/tags/v1.2.3 {remote_oid}") == (0, "")
    code, report = _pre_push(repo, f"refs/tags/v1.2.3 {tag} refs/tags/v1.2.3 {old}")
    assert code == 1
    assert "release_tag_immutable" in json.loads(report)["required_gaps"]
    git(repo, "tag", "-s", "-m", "wrong name", "v9.9.9", head)
    wrong = git(repo, "rev-parse", "refs/tags/v9.9.9")
    for target, gap in (
        ("refs/tags/v1.2.3", "release_tag_name_mismatch"),
        ("refs/tags/v9.9.9", "release_tag_version_mismatch"),
    ):
        code, report = _pre_push(repo, f"refs/tags/v9.9.9 {wrong} {target} {zero}")
        assert code == 1
        assert gap in json.loads(report)["required_gaps"]
    anchor = Path(git(repo, "config", "--path", "--get", "gpg.ssh.allowedSignersFile"))
    original = anchor.read_text(encoding="utf-8")
    try:
        anchor.write_text("", encoding="utf-8")
        code, report = _pre_push(repo, f"refs/tags/v1.2.3 {tag} refs/tags/v1.2.3 {zero}")
        assert code == 1
        assert "release_tag_source_untrusted" in json.loads(report)["required_gaps"]
    finally:
        anchor.write_text(original, encoding="utf-8")


def native_failed_result(effect, args, options, *, scope, boundary, root):
    """Execute native Git with either a refusing hook or a lost completion observation."""
    if boundary == "hook":
        root.mkdir()
        hook = root / "reference-transaction"
        hook.write_text('#!/bin/sh\n[ "$1" != prepared ] || { echo refused-proof >&2; exit 1; }\n')
        hook.chmod(0o700)
        options["environment"] = {
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "core.hooksPath",
            "GIT_CONFIG_VALUE_0": str(root),
        }
        return effect(*args, **options)
    completed = effect(*args, **options)
    if boundary == "native-observer":
        scope.setattr(
            git_effects, "observe_git_effect", Mock(side_effect=ValueError("observer unavailable"))
        )
    return subprocess.CompletedProcess(completed.args, 1, completed.stdout, b"refused-proof ACK")


@pytest.mark.parametrize(
    ("object_format", "native_version"), [("sha1", "VERSION"), ("sha256", "VERSION")]
)
@pytest.mark.parametrize("release_mirror", ["independent", "accepted_ff"])
def test_public_release_preserves_native_package_and_signed_tag(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    object_format: str,
    native_version: str,
    release_mirror: str,
) -> None:
    repo, main, old, head = accepted_release_fixture(
        tmp_path,
        object_format,
        native_version=native_version,
        retired_source=True,
        release_mirror=release_mirror,
    )
    assert proof_gaps(repo, head) == ["proof_lease_generation_stale"]
    previous = head if release_mirror == "accepted_ff" else old
    for ref, ref_before, gaps in (
        (
            "refs/heads/main",
            previous,
            ["release_ref_move_no_ref_intent"] if release_mirror == "independent" else [],
        ),
        ("refs/tags/experiment", "0" * len(head), []),
    ):
        report = ref_move_admission_report(
            root=repo, ref_name=ref, old_value=ref_before, new_value=head
        )
        assert report["required_gaps"] == gaps
        assert report["verdict"] == ("block" if gaps else "pass")
    refs = git(repo, "show-ref")
    preview = release_cli(repo, head, previous)
    assert preview["verdict"] == "pass", preview
    assert git(repo, "show-ref") == refs
    store = Path(git_common_dir(repo)) / "ethos/requests/release"
    store.mkdir(parents=True, exist_ok=True)
    # Count both in-process imports; native hooks qualify in their own processes.
    observed = Mock(wraps=release_source.accepted_release_source)
    monkeypatch.setattr(release_owner, "accepted_release_source", observed)
    monkeypatch.setattr(release_source, "accepted_release_source", observed)
    with FileLock(store / ".lock", timeout=0, preserve_lock_file=True):
        blocked = release_cli(repo, head, previous, "--apply", "--authorize", blocked=True)
    assert (blocked["state"], blocked["required_gaps"]) == ("waiting", ["release_in_progress"])
    assert observed.call_count == 0
    assert not list(store.glob("*.signing"))
    assert git(repo, "show-ref") == refs
    staged = signing_owner.create_signed_tag(
        repo, name="v1.2.3", head=head, staging=tmp_path / "tag"
    )
    rejected = run_ethos_blocked(
        "hook", "ref-transaction", "refs/tags/v1.2.3", "0" * len(head), staged, "--json", cwd=repo
    )
    assert rejected["required_gaps"] == ["release_ref_move_no_ref_intent"]
    assert "land --release" in rejected["next_action"]
    assert f"--release-head {previous}" in rejected["next_action"]
    assert "--tag v1.2.3" in rejected["next_action"]
    observed.reset_mock()
    applied = release_cli(repo, head, previous, "--apply", "--authorize")
    assert applied["verdict"] == "pass", applied
    assert observed.call_count == 2
    assert git(repo, "rev-parse", "main") == head
    assert git(main, "status", "--porcelain") == ""
    tag = git(repo, "rev-parse", "refs/tags/v1.2.3")
    with pytest.raises(ValueError, match="release_tag_name_mismatch"):
        release_ref_subject(repo, ref="refs/tags/v9.9.9", old="0" * len(head), new=tag)
    assert (repo / "VERSION").exists() == (native_version == "VERSION")
    repeated = release_cli(repo, head, previous, "--apply", "--authorize")
    assert (repeated["verdict"], repeated["state"]) == ("pass", "unchanged"), repeated
    # The repeat finds its tag held: it reads the stored request and observes, replaying nothing.
    assert observed.call_count == 4
    assert git(repo, "rev-parse", "refs/tags/v1.2.3") == tag

    peers = publication_peers(repo, tmp_path, f"{old}:refs/heads/main", object_format=object_format)
    report = push_admission_report(
        root=repo,
        target_ref="refs/heads/main",
        pushed_head=head,
        remote_head=old,
        remote_name="gitlab",
    )
    assert report["verdict"] == "pass", report
    assert report["commit_policy_admission"]["state"] == "accepted_content"
    assert report["commit_policy_admission"]["checked_commit_count"] == 0
    assert report["commit_policy_admission"]["remote_head"] == old
    assert report["commit_policy_admission"]["baseline_ref"] == "refs/heads/dev"
    assert report["accepted_closeout_effect"]
    assert_signed_publication(repo, peers, head, tag)


@pytest.mark.parametrize("changed_input", ["source", "accepted", "policy", "trust"])
def test_release_rechecks_exact_inputs_after_signing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, changed_input: str
) -> None:
    """An earlier source observation cannot authorize effects after signer-time drift."""
    repo, main, old, head = accepted_release_fixture(tmp_path)
    native = release_owner.create_signed_tag
    before_effect = []

    def sign_then_change(*args, **kwargs):
        oid = native(*args, **kwargs)
        if changed_input == "source":
            commit_fixture_file(repo, "README.md", "Changed source\n", "fix: change source")
        elif changed_input == "accepted":
            git(repo, "update-ref", "refs/heads/dev", old, head)
        elif changed_input == "policy":
            write_release_mirror(repo, "accepted_ff")
        else:
            anchor = Path(git(repo, "config", "--path", "--get", "gpg.ssh.allowedSignersFile"))
            assert anchor.read_text(encoding="utf-8")
            anchor.write_text("", encoding="utf-8")
        before_effect.append(git(repo, "show-ref"))
        return oid

    monkeypatch.setattr(release_owner, "create_signed_tag", sign_then_change)
    result = release_cli(repo, head, old, "--apply", "--authorize", blocked=True)
    gap = (
        "release_branch_policy_changed"
        if changed_input == "policy"
        else "release_tag_source_untrusted"
    )
    assert result["required_gaps"] == [gap], result
    assert len(before_effect) == 1
    assert git(repo, "show-ref") == before_effect[0]
    assert git(main, "rev-parse", "HEAD") == old
    assert "refs/tags/v1.2.3" not in before_effect[0]


def test_signed_release_tag_can_publish_only_selected_declared_peer(tmp_path: Path) -> None:
    repo, _main, old, head = accepted_release_fixture(tmp_path, release_mirror="accepted_ff")
    released = release_cli(repo, head, head, "--apply", "--authorize")
    assert released["verdict"] == "pass"
    peers = publication_peers(repo, tmp_path, f"{old}:refs/heads/main")
    git(repo, "remote", "set-url", "gitlab", str(tmp_path / "unavailable-gitlab.git"))

    preview = branch_publication(repo, head, "--peer", "github", target_ref="refs/tags/v1.2.3")
    assert preview["verdict"] == "pass"
    assert preview["summary"]["selected_peer_ids"] == ["github"]
    applied = apply_receipt(repo, preview["data"]["request_receipt"], head)
    assert (applied["verdict"], applied["state"]) == ("pass", "published")
    tag = git(repo, "rev-parse", "refs/tags/v1.2.3")
    assert git(peers["github"], "rev-parse", "refs/tags/v1.2.3") == tag
    assert git(peers["gitlab"], "for-each-ref", "--format=%(objectname)", "refs/tags/v1.2.3") == ""


def test_accepted_dev_delivery_preserves_history_and_exact_peer_cas(tmp_path: Path) -> None:
    """Accepted dev ships the same proved source to an old peer and an absent peer."""
    repo, _main, old, head = accepted_release_fixture(tmp_path)
    peers = publication_peers(repo, tmp_path, f"{old}:refs/heads/dev")
    git(peers["github"], "update-ref", "-d", "refs/heads/dev", old)
    peer_heads = {"gitlab": old, "github": "0" * len(head)}
    refs = git(repo, "show-ref")
    for remote, remote_head in peer_heads.items():
        report = push_admission_report(
            root=repo,
            target_ref="refs/heads/dev",
            pushed_head=head,
            remote_head=remote_head,
            remote_name=remote,
        )
        assert report["verdict"] == "pass", report
        commits = report["commit_policy_admission"]
        assert isinstance(commits, dict)
        assert commits["state"] == "accepted_content"
        assert commits["checked_commit_count"] == 0
        assert commits["remote_head"] == remote_head
        assert commits["baseline_ref"] == "refs/heads/dev"
        assert commits["history_signature_claimed"] is False
        code, report = _pre_push(
            repo, f"refs/heads/dev {head} refs/heads/dev {remote_head}", remote
        )
        assert code == 0, report
    assert git(repo, "show-ref") == refs

    preview = branch_publication(repo, head, target_ref="refs/heads/dev")
    assert preview["verdict"] == "pass", preview
    assert git(peers["gitlab"], "rev-parse", "refs/heads/dev") == old
    assert git(peers["github"], "for-each-ref", "--format=%(objectname)", "refs/heads/dev") == ""
    applied = apply_receipt(repo, preview["data"]["request_receipt"], head)
    assert (applied["verdict"], applied["state"]) == ("pass", "published"), applied
    for peer in peers.values():
        assert git(peer, "rev-parse", "refs/heads/dev") == head
        assert git(peer, "rev-parse", "refs/heads/dev^{tree}") == git(
            repo, "rev-parse", "HEAD^{tree}"
        )


@pytest.mark.parametrize(
    "boundary",
    ["plan-store", "ref-ack", "before-cas", "attestation", "hook", "native-ack", "native-observer"],
)
@pytest.mark.parametrize("release_mirror", ["independent", "accepted_ff"])
def test_release_faults_preserve_objects_and_recover_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, boundary: str, release_mirror: str
) -> None:
    """Real effects, compensation and actor fences share one recoverable request."""
    repo, main, old, head = accepted_release_fixture(tmp_path, release_mirror=release_mirror)
    request = partial(
        release_owner.promote_release,
        root=repo,
        head=head,
        previous=head if release_mirror == "accepted_ff" else old,
        tag="" if boundary == "before-cas" and release_mirror == "independent" else "v1.2.3",
        apply=True,
        authorized=True,
    )
    refs, attempted = git(repo, "show-ref"), []
    signing = Mock(wraps=signing_owner.run_git)
    monkeypatch.setattr(signing_owner, "run_git", signing)
    owner, name = {
        "hook": (git_effects, "_run_effect_program"),
        "native-ack": (git_effects, "_run_effect_program"),
        "native-observer": (git_effects, "_run_effect_program"),
        "attestation": (effect_attestation, "records"),
        "plan-store": (release_owner, "write_content_addressed"),
    }.get(boundary, (release_owner, "execute_git_effect"))
    effect = getattr(owner, name)

    def lose_ack(*args, **kwargs):
        if boundary == "attestation" and len(args) <= 2:
            return effect(*args, **kwargs)
        attempted.append(True)
        if owner is git_effects:
            return native_failed_result(
                effect, args, kwargs, scope=scope, boundary=boundary, root=tmp_path / "reject-hooks"
            )
        if boundary == "ref-ack":
            effect(*args, **kwargs)
        message = "injected acknowledgement loss"
        raise OSError(message)

    with monkeypatch.context() as scope:
        scope.setattr(owner, name, lose_ack)
        interrupted = request()
    assert interrupted["verdict"] == ("block" if boundary == "hook" else "unknown"), interrupted
    data = interrupted["data"]
    assert isinstance(data, dict)
    if owner is git_effects:
        failure = data["process_failure"]
        assert failure["code"] == "git_effect_cas_rejected"
        assert failure["cwd"] == str(repo)
        assert "refused-proof" in failure["observation"]["stderr"]
        assert failure["observation"]["returncode"] != 0
        assert failure["observation"]["outcome"] == (
            "unchanged" if boundary == "hook" else "unknown"
        )
    assert attempted == [True]
    if boundary not in {"ref-ack", "native-ack", "native-observer"}:
        assert git(repo, "show-ref") == refs
    if boundary == "before-cas":
        with monkeypatch.context() as scope:
            scope.setenv("ETHOS_ACTOR", "agent:test:case:another")
            rejected = request()
        assert rejected["verdict"] == "block", rejected
        assert rejected["required_gaps"] == ["release_request_actor_mismatch"]
        assert git(repo, "show-ref") == refs
    stored = Path(data["request"])
    original_request = stored.read_bytes() if stored.is_file() else None
    seed_executed_proof(repo, head)
    restored = request()
    assert restored["verdict"] == "pass", restored
    if original_request is not None:
        assert stored.read_bytes() == original_request
    # Every request signs its version's tag exactly once, whether it named the tag or derived it.
    assert sum(call.args[1:3] == ("tag", "-s") for call in signing.call_args_list) == 1
    assert git(repo, "rev-parse", "main") == head
    assert git(main, "status", "--porcelain") == ""
    assert not list((Path(git_common_dir(repo)) / "ethos/requests/release").glob("*.signing"))


@pytest.mark.parametrize("boundary", ["tag-object", "ref-cas"])
@pytest.mark.parametrize("release_mirror", ["independent", "accepted_ff"])
def test_killed_release_recovers_exact_native_objects(
    tmp_path: Path, boundary: str, release_mirror: str
) -> None:
    """Kill the writer after native success but before its caller gets the result."""
    repo, main, old, head = accepted_release_fixture(tmp_path, release_mirror=release_mirror)
    previous = head if release_mirror == "accepted_ff" else old
    marker = tmp_path / "effect-ready"
    script = """
import sys
from pathlib import Path
from tests.support.subprocesses import pause_after_effect
import ethos.adapters.mutation.accepted.release as release
import ethos.adapters.repo.git_effects as effects
repo, old, head, boundary, marker = sys.argv[1:]
owner, name = ((release, 'create_signed_tag') if boundary == 'tag-object'
               else (effects, '_run_effect_program'))
pause_after_effect(owner, name, Path(marker))
print(release.promote_release(root=Path(repo),head=head,previous=old,tag='v1.2.3',apply=True,authorized=True),flush=True)
"""
    kill_after_marker(repo, script, (str(repo), previous, head, boundary, str(marker)), marker)
    before = (
        marker.read_text()
        if boundary == "tag-object"
        else git(repo, "rev-parse", "refs/tags/v1.2.3")
    )
    result = release_cli(repo, head, previous, "--apply", "--authorize")
    assert result["verdict"] == "pass", result
    assert git(repo, "rev-parse", "refs/tags/v1.2.3") == before
    assert git(main, "status", "--porcelain") == ""
    assert not list((Path(git_common_dir(repo)) / "ethos/requests/release").glob("*.signing"))


def test_an_aligned_release_derives_its_tag_and_a_repeat_reports_unchanged(
    tmp_path: Path,
) -> None:
    """A request that names no tag releases under the committed version's tag, once."""
    repo, _main, _old, head = accepted_release_fixture(tmp_path, release_mirror="accepted_ff")
    refs = git(repo, "show-ref")

    preview = release_cli(repo, head, head, tag="")
    assert (preview["verdict"], preview["state"]) == ("pass", "ready_to_release"), preview
    assert preview["data"]["tag"] == "v1.2.3"
    assert "--tag v1.2.3" in preview["next_action"]
    assert git(repo, "show-ref") == refs

    applied = release_cli(repo, head, head, "--apply", "--authorize", tag="")
    assert (applied["verdict"], applied["state"]) == ("pass", "released"), applied
    assert git(repo, "rev-parse", "refs/tags/v1.2.3^{commit}") == head
    refs = git(repo, "show-ref")

    repeat = release_cli(repo, head, head, "--apply", "--authorize", tag="")
    assert (repeat["verdict"], repeat["state"]) == ("pass", "unchanged"), repeat
    assert repeat["next_action"] == ""
    assert repeat["next"]["kind"] == "done"
    assert repeat["data"]["attestation"]["id"] == applied["data"]["attestation"]["id"]
    assert git(repo, "show-ref") == refs


def test_a_repeated_release_reports_the_effect_already_held(tmp_path: Path) -> None:
    """A repeat of a released request reads its refs, reports unchanged and applies nothing."""
    repo, _main, old, head = accepted_release_fixture(tmp_path, release_mirror="independent")

    first = release_cli(repo, head, old, "--apply", "--authorize", tag="")
    assert (first["verdict"], first["state"]) == ("pass", "released"), first
    refs = git(repo, "show-ref")

    preview = release_cli(repo, head, old, tag="")
    repeat = release_cli(repo, head, old, "--apply", "--authorize", tag="")

    assert (preview["verdict"], preview["state"]) == ("pass", "unchanged"), preview
    assert "transition_plan" not in preview["data"]
    assert (repeat["verdict"], repeat["state"]) == ("pass", "unchanged"), repeat
    assert repeat["next_action"] == ""
    assert repeat["next"]["kind"] == "done"
    # The held repeat applies nothing; it still reports the one effect it already holds.
    assert repeat["data"]["attestation"]["id"] == first["data"]["attestation"]["id"]
    assert git(repo, "show-ref") == refs


def test_a_partially_synced_release_resumes_its_remaining_worktree(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One worktree's sync may run while another's is interrupted; the release finishes both."""
    repo, _main, old, head = accepted_release_fixture(tmp_path, release_mirror="independent")
    trailing = tmp_path / "release-trailing"
    synced = tmp_path / "release-synced"
    git(repo, "worktree", "add", "--force", str(trailing), "main")
    git(repo, "worktree", "add", "--force", str(synced), "main")
    settle = ref_worktrees.sync_worktree

    def fail_trailing(root: Path, path: Path, **kwargs: Any) -> Attestation:
        if path.resolve() == trailing.resolve():
            message = "fixture_worktree_sync_failed"
            raise ValueError(message)
        return settle(root, path, **kwargs)

    with monkeypatch.context() as interrupted_sync:
        interrupted_sync.setattr(ref_worktrees, "sync_worktree", fail_trailing)
        interrupted = release_cli(repo, head, old, "--apply", "--authorize", tag="", blocked=True)
    assert interrupted["required_gaps"] == ["release_worktree_sync_pending"], interrupted
    assert git(synced, "rev-parse", "HEAD") == head

    preview = release_cli(repo, head, old, tag="")
    assert (preview["verdict"], preview["state"]) == ("pass", "ready_to_release"), preview
    resumed = release_cli(repo, head, old, "--apply", "--authorize", tag="")
    assert (resumed["verdict"], resumed["state"]) == ("pass", "released"), resumed
    for path in (trailing, synced):
        assert git(path, "rev-parse", "HEAD") == head
        assert git(path, "status", "--short") == ""


def test_a_tagged_aligned_release_keeps_the_tag_effect_state(tmp_path: Path) -> None:
    """A tag is an update even when the release ref already equals the requested object."""
    repo, _main, _old, head = accepted_release_fixture(tmp_path, release_mirror="accepted_ff")

    preview = release_cli(repo, head, head, tag="v1.2.3")
    applied = release_cli(repo, head, head, "--apply", "--authorize", tag="v1.2.3")

    assert (preview["verdict"], preview["state"]) == ("pass", "ready_to_release"), preview
    assert (applied["verdict"], applied["state"]) == ("pass", "released"), applied
    assert applied["data"]["tag_oid"] == git(repo, "rev-parse", "refs/tags/v1.2.3")


@pytest.mark.parametrize(
    "gap", ["authorization", "dirty", "source", "main", "tag", "proof", "path"]
)
@pytest.mark.parametrize("release_mirror", ["independent", "accepted_ff"])
def test_release_public_rejection_preserves_all_refs(
    tmp_path: Path, gap: str, release_mirror: str
) -> None:
    """Each independent precondition fails before signing or moving any source."""
    repo, main, old, head = accepted_release_fixture(tmp_path, release_mirror=release_mirror)
    previous = head if release_mirror == "accepted_ff" else old
    if gap == "proof":
        git(repo, "update-ref", "-d", "refs/ethos/attestations-set")
    refs = git(repo, "show-ref")
    if gap == "dirty":
        (main / "untracked").write_text("preserve me")
    if gap == "main":
        previous = old if release_mirror == "accepted_ff" else "1" * 40
    if gap == "path":
        external = tmp_path / "outside-request-owner"
        external.mkdir()
        request_root = Path(git_common_dir(repo)) / "ethos/requests/release"
        request_root.parent.mkdir(parents=True, exist_ok=True)
        request_root.symlink_to(external, target_is_directory=True)
    result = release_cli(
        repo,
        old if gap == "source" else head,
        previous,
        "--apply",
        *(("--authorize",) if gap != "authorization" else ()),
        tag="v9.9.9" if gap == "tag" else "v1.2.3",
        blocked=True,
    )
    assert result["required_gaps"], result
    if gap == "tag":
        assert result["required_gaps"] == ["release_tag_version_mismatch"]
    if gap == "path":
        assert result["required_gaps"] == ["release_request_unsafe"]
        assert not tuple(external.iterdir())
    if gap == "main" and release_mirror == "accepted_ff":
        assert result["required_gaps"] == ["release_mirror_requires_accepted_closeout"]
        assert "land --closeout" in result["next_action"]
    assert git(repo, "show-ref") == refs
