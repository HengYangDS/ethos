"""Verify policy-bound native commit creation and signature-only replacement."""

import shlex
import subprocess
import sys
from typing import TYPE_CHECKING

import pytest

import ethos.adapters.repo.commit.creation as creation
from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.repo.git_object import commit_payload
from ethos.adapters.repo.trust_anchor.verification import verify_commit_trust
from ethos.contracts.outcome import OutcomeError
from ethos.repository.policy.commit import CommitPolicy
from tests.support.fixture_signer import configure_fixture_signer
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.private_addresses import PRIVATE_FORGE

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    "case", ["unconfigured", "missing", "invalid", "bad-program", "inline", "program"]
)
def test_signing_environment_requires_valid_explicit_repository_inputs(
    tmp_path: Path, case: str
) -> None:
    repo = init_git_repo(tmp_path / "repo")
    key = repo / "signing.pub"
    git(repo, "config", "--unset", "gpg.ssh.program")
    git(repo, "config", "--unset", "user.signingkey")
    if case != "unconfigured":
        git(repo, "config", "user.signingkey", str(key))
    if case != "missing":
        key.write_text("invalid\n" if case == "invalid" else "ssh-ed25519 AAAATEST fixture\n")
    if case in {"program", "bad-program"}:
        git(repo, "config", "gpg.ssh.program", sys.executable if case == "program" else "relative")
    if case not in {"inline", "program"}:
        gap = (
            "git_effect_signing_program_invalid"
            if case == "bad-program"
            else "git_effect_signing_key_invalid"
        )
        with pytest.raises(ValueError, match=gap):
            creation.commit_environment(repo, None)
        return

    result = creation.commit_environment(repo, {"KEEP": "value"})

    expected = [("commit.gpgSign", "true"), ("gpg.format", "ssh")]
    if case == "program":
        expected.append(("gpg.ssh.program", sys.executable))
    expected.append(
        ("user.signingkey", str(key) if case == "program" else "key::ssh-ed25519 AAAATEST fixture")
    )
    assert [
        (result[f"GIT_CONFIG_KEY_{i}"], result[f"GIT_CONFIG_VALUE_{i}"])
        for i in range(int(result["GIT_CONFIG_COUNT"]))
    ] == expected
    assert result["KEEP"] == "value"


@pytest.mark.parametrize("case", ["signed", "missing", "untrusted", "git-failed"])
def test_creation_signs_every_object_and_rejects_an_unverified_outcome(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: str
) -> None:
    policy = CommitPolicy(subject_pattern=r"^fix: .+", signing_format="ssh")
    monkeypatch.setattr(creation, "commit_policy_for_revision", lambda _root, _revision: policy)
    monkeypatch.setattr(creation, "_config", lambda *_args: "false")
    monkeypatch.setattr(creation, "commit_environment", lambda *_args: {"POLICY_SIGNER": "1"})
    verified = []

    def verify(
        root: Path, selected: CommitPolicy, revision: str, *, verify_trust: bool
    ) -> dict[str, object]:
        verified.append((root, selected, revision, verify_trust))
        untrusted = ["git_signature_untrusted", "git_signer_unbound"] if case == "untrusted" else []
        return {"required_gaps": untrusted}

    monkeypatch.setattr(creation, "commit_policy_report", verify)
    calls = []

    def runner(_root: Path, *args: str, **kwargs: object) -> subprocess.CompletedProcess[str]:
        calls.append((args, kwargs))
        return subprocess.CompletedProcess(
            args,
            2 if case == "git-failed" else 0,
            "" if case == "missing" else "c" * 40 + "\n",
            "git failed" if case == "git-failed" else "",
        )

    def create() -> subprocess.CompletedProcess[str]:
        return creation.create_git_commit(
            tmp_path, tree="a" * 40, parent="b" * 40, message="fix: exact subject", runner=runner
        )

    refused = {
        "missing": ("git_effect_signed_commit_missing",),
        "untrusted": ("git_signature_untrusted", "git_signer_unbound"),
    }.get(case)
    if refused is not None:
        with pytest.raises(OutcomeError) as caught:
            create()
        assert caught.value.outcome.gaps == refused
    else:
        result = create()
        assert result.returncode == (2 if case == "git-failed" else 0)
        assert result.stderr == ("git failed" if case == "git-failed" else "")
    assert "-S" in calls[0][0]
    assert calls[0][1]["env"] == {"POLICY_SIGNER": "1"}
    assert verified == (
        [(tmp_path, policy, "c" * 40, True)] if case in {"signed", "untrusted"} else []
    )


@pytest.mark.parametrize(
    ("message", "gap"),
    [
        ("bootstrap Commitment v2", "commit_subject_invalid:bootstrap Commitment v2"),
        (f"fix: mirror\n\nFrom http://{PRIVATE_FORGE}/team/repo", "commit_message_private_address"),
    ],
    ids=["subject", "private-address"],
)
def test_invalid_message_never_reaches_git(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, message: str, gap: str
) -> None:
    policy = CommitPolicy(subject_pattern=r"^fix: .+", signing_format="ssh")
    monkeypatch.setattr(creation, "commit_policy_for_revision", lambda _root, _revision: policy)
    with pytest.raises(ValueError, match=f"^{gap}$"):
        creation.create_git_commit(
            tmp_path,
            tree="a" * 40,
            parent="b" * 40,
            message=message,
            runner=lambda *_a, **_k: pytest.fail("Git must not run"),
        )


def test_identity_refusal_carries_every_gap(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    policy = CommitPolicy(subject_pattern=r"^fix: .+", signing_format="ssh")
    monkeypatch.setattr(creation, "commit_policy_for_revision", lambda _root, _revision: policy)
    monkeypatch.setattr(
        creation, "prospective_identity_gaps", lambda *_a, **_k: ["first", "second"]
    )
    with pytest.raises(OutcomeError) as refused:
        creation.create_git_commit(tmp_path, tree="a" * 40, parent="b" * 40, message="fix: one")
    assert refused.value.outcome.gaps == ("first", "second")


@pytest.mark.parametrize("role", ["author", "committer"])
def test_a_lifecycle_commit_with_an_empty_address_is_refused_before_git(
    tmp_path: Path, role: str
) -> None:
    """The repository declares no commit policy, so no role is constrained; the address still is."""
    repo = init_git_repo(tmp_path / "repo")
    head = git(repo, "rev-parse", "HEAD")
    with pytest.raises(OutcomeError) as refused:
        creation.create_git_commit(
            repo,
            tree=git(repo, "rev-parse", "HEAD^{tree}"),
            parent=head,
            message="chore: paradigm grammar",
            environment={f"GIT_{role.upper()}_EMAIL": ""},
            runner=lambda *_a, **_k: pytest.fail("Git must not create the object"),
        )
    assert refused.value.outcome.gaps == (f"commit_{role}_identity_unavailable",)


def test_a_release_tag_with_an_empty_tagger_address_is_refused_before_signing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = init_git_repo(tmp_path / "repo")
    configure_fixture_signer(repo, own=tmp_path)
    head = git(repo, "rev-parse", "HEAD")
    monkeypatch.setenv("GIT_COMMITTER_EMAIL", "")
    staging = tmp_path / "tag"
    with pytest.raises(ValueError, match=r"^release_tag_tagger_identity_unavailable$"):
        creation.create_signed_tag(repo, name="v1.2.3", head=head, staging=staging)
    assert not (staging / "signing").exists()
    assert git(staging, "tag", "--list") == ""
    assert git(repo, "tag", "--list") == ""


def _signature_repository(tmp_path: Path, object_format: str) -> Path:
    repo = init_git_repo(tmp_path / "repo", object_format=object_format)
    workspace = repo / ".ethos/workspace.toml"
    workspace.parent.mkdir()
    workspace.write_text('[commit_policy]\nsubject_pattern = "^fix: .+"\n')
    git(repo, "add", ".ethos/workspace.toml")
    # Signature-only replacement needs an unsigned source object to replace.
    git(repo, "-c", "commit.gpgsign=false", "commit", "-m", "fix: declare the subject grammar")
    configure_fixture_signer(repo, own=tmp_path)
    return repo


def _unsigned_commit(repo: Path, subject: str) -> str:
    """Create the unsigned source object a signature-only replacement needs."""
    git(repo, "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-m", subject)
    return git(repo, "rev-parse", "HEAD")


@pytest.mark.parametrize("object_format", ["sha1", "sha256"])
def test_merge_creation_signs_both_native_parents(tmp_path: Path, object_format: str) -> None:
    """The shared creator verifies a native signed multi-parent object without moving refs."""
    repo = _signature_repository(tmp_path, object_format)
    head, earlier = git(repo, "rev-parse", "HEAD"), git(repo, "rev-parse", "HEAD^")
    created = creation.create_git_commit(
        repo,
        tree=git(repo, "rev-parse", "HEAD^{tree}"),
        parent=head,
        additional_parents=(earlier,),
        message="fix: preserve both parents",
    )
    assert created.returncode == 0, created.stderr
    oid = created.stdout.strip()
    assert git(repo, "rev-list", "--parents", "-n", "1", oid).split()[1:] == [head, earlier]
    assert verify_commit_trust(repo, oid)["verdict"] == "pass"
    assert git(repo, "rev-parse", "HEAD") == head


@pytest.mark.parametrize("object_format", ["sha1", "sha256"])
def test_root_creation_signs_an_object_without_a_parent(tmp_path: Path, object_format: str) -> None:
    """A formed repository's first commit uses the same signed, verified creator."""
    repo = _signature_repository(tmp_path, object_format)
    head = git(repo, "rev-parse", "HEAD")
    created = creation.create_git_commit(
        repo,
        tree=git(repo, "rev-parse", "HEAD^{tree}"),
        parent=None,
        message="fix: start a root object",
    )
    assert created.returncode == 0, created.stderr
    oid = created.stdout.strip()
    assert git(repo, "rev-list", "--parents", "-n", "1", oid) == oid
    assert verify_commit_trust(repo, oid)["verdict"] == "pass"
    assert git(repo, "rev-parse", "HEAD") == head


def test_signer_check_and_its_local_repair_have_one_owner(tmp_path: Path) -> None:
    """Status reports the same signer gap that lifecycle commit creation raises."""
    repo = init_git_repo(tmp_path / "repo")
    assert creation.commit_signer_gaps(repo) == []
    git(repo, "config", "--unset", "user.signingkey")
    assert creation.commit_signer_gaps(repo) == ["git_effect_signing_key_invalid"]
    quoted = shlex.quote(str(repo))
    assert creation.commit_signer_action(repo, "git_effect_signing_key_invalid") == (
        f"git -C {quoted} config --local user.signingkey <absolute-ssh-public-key>"
    )
    assert creation.commit_signer_action(repo, "git_effect_signing_program_invalid") == (
        f"git -C {quoted} config --local gpg.ssh.program <absolute-executable>"
    )


@pytest.mark.parametrize("object_format", ["sha1", "sha256"])
@pytest.mark.parametrize("parent_count", [0, 1, 2])
def test_signed_replacement_preserves_native_payload_without_ref_mutation(
    tmp_path: Path, object_format: str, parent_count: int
) -> None:
    repo = _signature_repository(tmp_path, object_format)
    tree = git(repo, "rev-parse", "HEAD^{tree}")
    parents = [git(repo, "rev-parse", "HEAD"), git(repo, "rev-parse", "HEAD^")][:parent_count]
    payload = (
        f"tree {tree}\n"
        + "".join(f"parent {parent}\n" for parent in parents)
        + "author Original <original@example.invalid> 100 +0100\n"
        + "committer Original <original@example.invalid> 200 -0700\n"
    ).encode() + b"encoding UTF-8\r\nx-extra preserved\n continuation\r\n\nfix: exact bytes\r\n"
    old = (
        creation.run_git(
            repo, "hash-object", "-t", "commit", "-w", "--stdin", stdin=payload, text=False
        )
        .stdout.decode()
        .strip()
    )
    before = git(repo, "show-ref"), (repo / ".git/index").read_bytes()

    new = creation.create_signed_replacement(repo, old)

    assert new != old
    assert commit_payload(repo, new) == payload
    assert verify_commit_trust(repo, new)["verdict"] == "pass"
    assert (git(repo, "show-ref"), (repo / ".git/index").read_bytes()) == before


@pytest.mark.parametrize("failure", ["signed", "foreign-subject", "untrusted", "missing-key"])
def test_signed_replacement_rejects_invalid_source_and_trust(tmp_path: Path, failure: str) -> None:
    repo = _signature_repository(tmp_path, "sha1")
    old = git(repo, "rev-parse", "HEAD")
    if failure == "signed":
        old = creation.create_signed_replacement(repo, old)
    elif failure == "foreign-subject":
        old = _unsigned_commit(repo, "invalid subject")
    elif failure == "untrusted":
        (tmp_path / "trust/allowed-signers").write_text("")
    else:
        (tmp_path / "signer.pub").unlink()
    before = git(repo, "show-ref"), (repo / ".git/index").read_bytes()

    gap = {
        "signed": "signature_repair_source_not_unsigned",
        "foreign-subject": "commit_subject_invalid",
        "untrusted": "commit_signature_untrusted",
        "missing-key": "git_effect_signing_key_invalid",
    }[failure]
    with pytest.raises(ValueError, match=gap) as caught:
        creation.create_signed_replacement(repo, old)

    assert (git(repo, "show-ref"), (repo / ".git/index").read_bytes()) == before
    if failure == "untrusted":
        assert isinstance(caught.value, ProcessExecutionError)
        new = str(caught.value.observation["replacement"])
        assert commit_payload(repo, new) == commit_payload(repo, old)
        assert caught.value.observation["refs_changed"] is False


@pytest.mark.parametrize("failure", ["subject", "signer", "object-write"])
def test_signed_replacement_preserves_failure_boundary_and_never_moves_refs(
    tmp_path, monkeypatch, failure
):
    repo = _signature_repository(tmp_path, "sha1")
    if failure == "subject":
        _unsigned_commit(repo, "invalid subject")
    elif failure == "signer":
        git(repo, "config", "gpg.ssh.program", sys.executable)
    old = git(repo, "rev-parse", "HEAD")
    before = git(repo, "show-ref"), (repo / ".git/index").read_bytes()
    native_git = creation.run_git

    def fail_write(root, *args, **kwargs):
        if args[:1] == ("hash-object",):
            return subprocess.CompletedProcess(args, 1, b"", b"object store unavailable")
        return native_git(root, *args, **kwargs)

    if failure == "object-write":
        monkeypatch.setattr(creation, "run_git", fail_write)
    gap = {
        "subject": "commit_subject_invalid",
        "signer": "signature_repair_signing_failed",
        "object-write": "signature_repair_object_failed:object store unavailable",
    }[failure]
    with pytest.raises(ValueError, match=gap):
        creation.create_signed_replacement(repo, old)
    assert (git(repo, "show-ref"), (repo / ".git/index").read_bytes()) == before
    assert list((repo / ".git").glob("ethos-signature-*")) == []


@pytest.mark.parametrize("failure", ["observe", "payload"])
def test_signed_replacement_preserves_created_oid_when_validation_fails(
    tmp_path, monkeypatch, failure
):
    repo = _signature_repository(tmp_path, "sha1")
    old = git(repo, "rev-parse", "HEAD")
    before = git(repo, "show-ref"), (repo / ".git/index").read_bytes()
    native_payload = creation.commit_payload

    def observe(root, revision):
        if revision != old:
            if failure == "observe":
                error = "object observation unavailable"
                raise OSError(error)
            return b"different payload"
        return native_payload(root, revision)

    monkeypatch.setattr(creation, "commit_payload", observe)
    gap = (
        "object observation unavailable"
        if failure == "observe"
        else "signature_repair_payload_changed"
    )
    with pytest.raises(ProcessExecutionError, match=gap) as caught:
        creation.create_signed_replacement(repo, old)
    observed = caught.value.observation
    assert observed["validation_verdict"] == ("unknown" if failure == "observe" else "block")
    assert caught.value.outcome.verdict == observed["validation_verdict"]
    assert native_payload(repo, str(observed["replacement"])) == native_payload(repo, old)
    assert (git(repo, "show-ref"), (repo / ".git/index").read_bytes()) == before
    assert list((repo / ".git").glob("ethos-signature-*")) == []
