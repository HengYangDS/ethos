"""Exercise commit policy over exact messages, identities and introduced ranges."""

import subprocess
from pathlib import Path
from typing import cast

import pytest

import ethos.adapters.repo.commit.admission as admission
import ethos.adapters.repo.commit.integration as integration
import ethos.adapters.repo.trust_anchor.verification as verification
from ethos.adapters.repo.git_object import observe_commit
from ethos.adapters.repo.git_object import zero_oid
from ethos.repository.policy.commit import CommitPolicy
from ethos.repository.policy.commit import commit_policy_from_text
from tests.support.ethos_cli_runner import run_ethos
from tests.support.governed_repository import commit_fixture_file
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import lane_start_arguments
from tests.support.private_addresses import DOCUMENTATION_FORGE
from tests.support.private_addresses import PRIVATE_FORGE
from tests.unit.adapters.repo.commit.support import commit_named
from tests.unit.adapters.repo.commit.support import policy_text
from tests.unit.adapters.repo.commit.support import range_report
from tests.unit.cli.land.publication.support import branch_publication_fixture

PRIVATE_GAP = "commit_message_private_address"


def _policy() -> CommitPolicy:
    return CommitPolicy(subject_pattern=r"^fix: .+", signing_format="ssh")


@pytest.mark.parametrize(
    ("returncode", "records", "expected"),
    [
        (1, b"", "commit_policy_index_unreadable"),
        (0, b"", None),
        (0, b"100644 a 0\twrong\0", "commit_policy_index_invalid"),
        (0, b"100644 a 1\t.ethos/workspace.toml\0", "commit_policy_index_unmerged"),
        (0, b"120000 a 0\t.ethos/workspace.toml\0", "commit_policy_index_invalid"),
        (
            0,
            b"100644 a 1\t.ethos/workspace.toml"
            + bytes([0])
            + b"100644 b 2\t.ethos/workspace.toml"
            + bytes([0]),
            "commit_policy_index_unmerged",
        ),
        (0, b"100644 a 0\t.ethos/workspace.toml\0", "valid"),
    ],
)
def test_indexed_policy_projection_matrix(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    returncode: int,
    records: bytes,
    expected: str | None,
) -> None:
    monkeypatch.setattr(admission, "peel_commit", lambda *_args: "")
    message = tmp_path / "COMMIT_EDITMSG"
    message.write_text("fix: indexed policy\n", encoding="utf-8")

    def run_git(_root: Path, *args: str, **_kwargs: object) -> subprocess.CompletedProcess:
        if args[0] == "var":  # every role's identity is read; this matrix is about the index
            return subprocess.CompletedProcess(
                args, 0, "ETHOS Test <test@example.invalid> 0 +0000\n", ""
            )
        return subprocess.CompletedProcess(
            args,
            0 if args[0] == "cat-file" else returncode,
            policy_text().encode() if args[0] == "cat-file" else records,
            b"",
        )

    monkeypatch.setattr(admission, "run_git", run_git)
    if isinstance(expected, str) and expected != "valid":
        with pytest.raises(ValueError, match=f"^{expected}$"):
            admission.commit_message_report(tmp_path, message)
    else:
        report = admission.commit_message_report(tmp_path, message)
        assert report["state"] == "subject_admitted"


@pytest.mark.parametrize(
    ("subject", "policy", "state", "gap"),
    [
        (None, None, "blocked", "commit_message_unreadable"),
        ("chore: paradigm grammar", None, "subject_admitted", ""),
        ("anything", None, "blocked", "commit_subject_invalid:anything"),
        ("fix: accepted", _policy(), "subject_admitted", ""),
        ("invalid", _policy(), "blocked", "commit_subject_invalid:invalid"),
    ],
)
def test_commit_message_report_matrix(
    tmp_path: Path, subject: str | None, policy: CommitPolicy | None, state: str, gap: str
) -> None:
    repo = init_git_repo(tmp_path / "repo")
    if policy is not None:
        (repo / ".ethos").mkdir(exist_ok=True)
        (repo / ".ethos/workspace.toml").write_text(policy_text(), encoding="utf-8")
        git(repo, "add", ".ethos/workspace.toml")
    message = repo / "COMMIT_EDITMSG"
    if subject is not None:
        message.write_text(subject + "\nbody\n", encoding="utf-8")
    report = admission.commit_message_report(repo, message)

    assert report["state"] == state
    assert report["required_gaps"] == ([gap] if gap else [])


@pytest.mark.parametrize("role", ["author", "committer"])
def test_an_empty_address_is_refused_without_a_commit_policy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, role: str
) -> None:
    """Git writes `Name <>` for an empty email; no governed commit may carry one."""
    repo = init_git_repo(tmp_path / "repo")
    # An unset identity variable falls back to repository config; without it Git auto-detects an
    # address from the host, which fails where the hostname carries no domain.
    git(repo, "config", "user.email", "test@example.invalid")
    message = repo / "COMMIT_EDITMSG"
    message.write_text("chore: paradigm grammar\n", encoding="utf-8")
    monkeypatch.setenv(f"GIT_{role.upper()}_EMAIL", "")
    report = admission.commit_message_report(repo, message)
    assert report["required_gaps"] == [f"commit_{role}_identity_unavailable"]
    monkeypatch.delenv(f"GIT_{role.upper()}_EMAIL")
    assert admission.commit_message_report(repo, message)["state"] == "subject_admitted"


@pytest.mark.parametrize(
    ("message", "gaps"),
    [
        (f"chore: mirror\n\nFrom http://{PRIVATE_FORGE}/team/repo\n", [PRIVATE_GAP]),
        (f"Merge branch 'dev' of http://{PRIVATE_FORGE}/team/repo\n", [PRIVATE_GAP]),
        (f"chore: mirror\n\nFrom http://{DOCUMENTATION_FORGE}/team/repo\n", []),
        (f"chore: mirror\n\n# {'-' * 24} >8 {'-' * 24}\n-remote http://{PRIVATE_FORGE}\n", []),
        ("chore: merge\n\nSee merge request dig/research/team/ethos!7\n", []),
    ],
    ids=["body", "subject", "documentation", "scissors", "merge-path"],
)
def test_commit_message_report_judges_the_whole_message(
    tmp_path: Path, message: str, gaps: list[str]
) -> None:
    """A private address anywhere above the scissors line blocks, and no gap repeats it."""
    repo = init_git_repo(tmp_path / "repo")
    (repo / "COMMIT_EDITMSG").write_text(message, encoding="utf-8")
    report = admission.commit_message_report(repo, repo / "COMMIT_EDITMSG")
    assert report["required_gaps"] == gaps


def test_introduced_commit_naming_a_private_address_blocks_the_range(tmp_path: Path) -> None:
    """A publication's introduced range judges each whole message and names the revision."""
    repo = init_git_repo(tmp_path / "repo")
    baseline = git(repo, "rev-parse", "HEAD")
    head = commit_named(repo, f"chore: mirror\n\nFrom http://{PRIVATE_FORGE}/team/repo", "mirror")
    report = range_report(repo, proposed=head, remote=baseline)
    assert report["required_gaps"] == [f"{PRIVATE_GAP}:{head}"]


@pytest.mark.parametrize("object_format", ["sha1", "sha256"])
def test_fast_forward_range_is_oldest_first_and_excludes_old_history(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, object_format: str
) -> None:
    repo = init_git_repo(tmp_path / object_format, object_format=object_format)
    baseline = git(repo, "rev-parse", "HEAD")
    first = commit_named(repo, "fix: first", "first", policy=policy_text())
    second = commit_named(repo, "fix: second", "second")
    batches: list[tuple[str, ...]] = []

    def observe(root: Path, revisions: tuple[str, ...]) -> tuple[dict[str, object], ...]:
        batches.append(revisions)
        return tuple(observe_commit(root, revision) for revision in revisions)

    monkeypatch.setattr(integration, "observe_commits", observe, raising=False)

    report = range_report(repo, proposed=second, remote=baseline)

    assert report["verdict"] == "pass"
    assert report["update_kind"] == "existing"
    assert report["baseline_commit"] == baseline
    assert report["revisions"] == [first, second]
    assert report["checked_commit_count"] == 2
    assert batches == [(first, second)]


def test_non_fast_forward_range_is_the_newly_reachable_set(tmp_path: Path) -> None:
    repo = init_git_repo(tmp_path / "repo")
    baseline = git(repo, "rev-parse", "HEAD")
    git(repo, "checkout", "-b", "remote-line")
    remote = commit_named(repo, "legacy remote subject", "remote")
    git(repo, "checkout", "dev")
    proposed = commit_named(repo, "fix: replacement", "replacement", policy=policy_text())

    report = range_report(repo, proposed=proposed, remote=remote)

    assert git(repo, "rev-parse", "HEAD~1") == baseline
    assert report["verdict"] == "pass"
    assert report["revisions"] == [proposed]


@pytest.mark.parametrize("case", ["proposal", "diverged", "explicit", "missing", "unreadable"])
def test_new_ref_baseline_matrix(tmp_path: Path, case: str) -> None:
    repo = init_git_repo(tmp_path / "repo")
    baseline = git(repo, "rev-parse", "HEAD")
    remote_name = "upstream" if case == "proposal" else "origin"
    target = (
        "refs/heads/proposal/feature" if case in {"proposal", "diverged"} else "refs/heads/topic"
    )
    trusted = baseline if case == "explicit" else "missing" if case == "unreadable" else ""
    if case == "diverged":
        git(repo, "checkout", "-b", "remote-line")
        remote = commit_named(repo, "remote history", "remote")
        git(repo, "update-ref", "refs/remotes/origin/dev", remote)
        git(repo, "checkout", "dev")
    elif case == "proposal":
        git(repo, "update-ref", "refs/remotes/upstream/dev", baseline)
    proposed = commit_named(repo, "fix: proposed", "proposed", policy=policy_text())

    report = range_report(
        repo,
        proposed=proposed,
        remote=zero_oid(repo),
        target=target,
        remote_name=remote_name,
        trusted_baseline=trusted,
    )

    if case in {"proposal", "explicit"}:
        assert report["verdict"] == "pass"
        assert report["baseline_commit"] == baseline
        assert report["revisions"] == [proposed]
        expected_source = (
            "declared_remote_accepted_ref" if case == "proposal" else "explicit_trusted_baseline"
        )
        assert report["baseline_source"] == expected_source
    else:
        assert report["verdict"] == "block"
        assert report["checked_commit_count"] == 0
        marker = {
            "diverged": "commit_range_trusted_baseline_not_ancestor:",
            "missing": "commit_range_trusted_baseline_required:",
            "unreadable": "commit_range_trusted_baseline_unreadable:missing",
        }[case]
        assert cast("list[str]", report["required_gaps"])[0].startswith(marker)


def test_diverged_proposal_selects_its_accepted_native_lane_birth(tmp_path: Path) -> None:
    """Real lane.start and candidate.accept effects select the range; a lane name alone cannot."""
    accepted_root, _, accepted = branch_publication_fixture(tmp_path, accepted=True)
    started = run_ethos(*lane_start_arguments(accepted_root), cwd=accepted_root)["data"]
    lane = Path(started["path"])
    proposed = commit_fixture_file(lane, "FIX.md", "# fix\n", "fix: historical maintenance")
    git(lane, "checkout", "-q", "--detach", f"{accepted}~1")
    later = commit_fixture_file(lane, "LATER.md", "# later\n", "fix: later accepted line")
    git(lane, "checkout", "-q", "-")
    git(lane, "update-ref", "refs/remotes/origin/dev", later)

    reports = {
        root: range_report(
            root, proposed=proposed, remote=zero_oid(lane), target="refs/heads/proposal/feature"
        )
        for root in (lane, accepted_root)
    }

    assert reports[lane]["verdict"] == "pass"
    assert reports[lane]["baseline_commit"] == accepted
    assert reports[lane]["baseline_source"] == "native_lane_birth_accepted_provenance"
    assert reports[lane]["revisions"] == [proposed]
    gap = cast("list[str]", reports[accepted_root]["required_gaps"])[0]
    assert gap.startswith("commit_range_trusted_baseline_not_ancestor:")


@pytest.mark.parametrize("tagged_endpoint", ["baseline", "proposed"])
def test_delete_and_annotated_tag_endpoints(tmp_path: Path, tagged_endpoint: str) -> None:
    repo = init_git_repo(tmp_path / "repo")
    baseline = git(repo, "rev-parse", "HEAD")
    proposed = commit_named(repo, "fix: tagged", "tagged", policy=policy_text())
    commit = baseline if tagged_endpoint == "baseline" else proposed
    tag = f"{tagged_endpoint}-tag"
    git(repo, "tag", "-a", "-m", tag, tag, commit)
    tag_object = git(repo, "rev-parse", f"refs/tags/{tag}")

    report = range_report(
        repo,
        proposed=tag_object if tagged_endpoint == "proposed" else proposed,
        remote=tag_object if tagged_endpoint == "baseline" else baseline,
    )
    deleted = range_report(repo, proposed=zero_oid(repo), remote=proposed)

    assert report["verdict"] == "pass"
    assert (report["baseline_commit"], report["proposed_commit"]) == (baseline, proposed)
    assert deleted["state"] == "no_range"
    assert deleted["revisions"] == []


@pytest.mark.parametrize("case", ["absent", "malformed", "unreadable"])
def test_tip_policy_projection_matrix(tmp_path: Path, case: str) -> None:
    repo = init_git_repo(tmp_path / "repo")
    baseline = git(repo, "rev-parse", "HEAD")
    policy = (
        None if case == "absent" else "[commit_policy\n" if case == "malformed" else policy_text()
    )
    proposed = commit_named(
        repo, "unconstrained subject" if policy is None else "fix: policy", case, policy=policy
    )
    if case == "unreadable":
        oid = git(repo, "rev-parse", f"{proposed}:.ethos/workspace.toml")
        (repo / ".git/objects" / oid[:2] / oid[2:]).unlink()

    report = range_report(repo, proposed=proposed, remote=baseline)

    if case == "absent":
        assert report["verdict"] == "block"
        assert cast("list[str]", report["required_gaps"])[0].startswith(
            f"commit_subject_invalid:{proposed}:"
        )
    else:
        assert report["verdict"] == "block"
        assert report["checked_commit_count"] == 0
        marker = (
            "commit_policy_toml_invalid:"
            if case == "malformed"
            else f"commit_policy_projection_unreadable:{proposed}"
        )
        assert cast("list[str]", report["required_gaps"])[0].startswith(marker)


def test_invalid_subject_identifies_the_exact_introduced_commit(tmp_path: Path) -> None:
    repo = init_git_repo(tmp_path / "repo")
    baseline = git(repo, "rev-parse", "HEAD")
    proposed = commit_named(repo, "invalid subject", "invalid", policy=policy_text())

    report = range_report(repo, proposed=proposed, remote=baseline)

    gap = f"commit_subject_invalid:{proposed}:invalid subject"
    assert report["violations"] == [
        {"commit": proposed, "subject": "invalid subject", "required_gaps": [gap]}
    ]
    assert report["required_gaps"] == [gap]


@pytest.mark.parametrize(
    ("policy", "signature", "trust", "expected", "state"),
    [
        (_policy(), "ssh", None, ["commit_subject_invalid:{revision}:invalid"], "present"),
        (_policy(), "", None, ["commit_signature_missing:{revision}"], "missing"),
        (
            _policy(),
            "openpgp",
            None,
            ["commit_signature_format_mismatch:{revision}:expected=ssh:observed=openpgp"],
            "format_mismatch",
        ),
        (_policy(), "ssh", [], [], "present"),
        (_policy(), "ssh", ["git_signature_untrusted"], ["git_signature_untrusted"], "present"),
    ],
)
def test_object_policy_and_optional_trust_matrix(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    policy: CommitPolicy,
    signature: str,
    trust: list[str] | None,
    expected: list[str],
    state: str,
) -> None:
    repo = init_git_repo(tmp_path / "repo")
    baseline = git(repo, "rev-parse", "HEAD")
    revision = commit_named(repo, "fix: signed", "signed")
    monkeypatch.setattr(
        admission,
        "observe_commit",
        lambda *_args: {
            "state": "current",
            "object_oid": revision,
            "author": {"name": "Author"},
            "committer": {"name": "Committer"},
            "subject": "invalid" if expected and "subject" in expected[0] else "fix: valid",
            "signature": {"present": bool(signature), "format": signature},
            "required_gaps": [],
        },
    )
    monkeypatch.setattr(
        integration,
        "observe_commits",
        lambda root, revisions: tuple(admission.observe_commit(root, item) for item in revisions),
    )
    verified: list[str] = []
    monkeypatch.setattr(
        verification,
        "verify_git_object_trust",
        lambda _root, value, _kind: verified.append(value) or {"required_gaps": trust or []},
    )
    monkeypatch.setattr(integration, "verify_commit_trust", admission.verify_commit_trust)

    report = admission.commit_policy_report(
        tmp_path, policy, revision, verify_trust=trust is not None
    )

    formatted = [gap.format(revision=revision) for gap in expected]
    assert report["required_gaps"] == formatted
    assert report["verdict"] == ("block" if formatted else "pass")
    assert verified == ([revision] if trust is not None else [])
    if trust is not None:
        assert (
            integration.validate_replayed_commits(
                repo, baseline_commit=baseline, proposed_commit=revision, policy=policy
            )
            == formatted
        )
        # Both policy evaluations share one fresh native signature verification.
        assert verified == [revision] * 2
    assert report["head"] == {
        "object_oid": revision,
        "subject": "invalid" if expected and "subject" in expected[0] else "fix: valid",
        "author": {"name": "Author"},
        "committer": {"name": "Committer"},
    }
    assert cast("dict[str, object]", report["signature"])["state"] == state


@pytest.mark.parametrize(
    ("coordinate", "expected"),
    [
        ("proposed", "commit_range_proposed_unreadable:missing"),
        ("remote", "commit_range_remote_unreadable:missing"),
    ],
)
def test_unreadable_endpoint_fails_closed(tmp_path: Path, coordinate: str, expected: str) -> None:
    repo = init_git_repo(tmp_path / "repo")
    head = git(repo, "rev-parse", "HEAD")

    report = range_report(
        repo,
        proposed="missing" if coordinate == "proposed" else head,
        remote="missing" if coordinate == "remote" else head,
    )

    assert report["required_gaps"] == [expected]


def test_unreadable_introduced_range_fails_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = init_git_repo(tmp_path / "repo")
    baseline = git(repo, "rev-parse", "HEAD")
    proposed = commit_named(repo, "fix: range", "range", policy=policy_text())
    run_git = integration.run_git
    monkeypatch.setattr(
        integration,
        "run_git",
        lambda root, *args, **kwargs: (
            subprocess.CompletedProcess(args, 1, "", "range unreadable")
            if args[0] == "rev-list"
            else run_git(root, *args, **kwargs)
        ),
    )

    report = range_report(repo, proposed=proposed, remote=baseline)

    assert report["required_gaps"] == [f"commit_range_unreadable:{baseline}:{proposed}"]


@pytest.mark.parametrize(
    "case", ["valid", "invalid", "unreadable", "absent", "candidate_subject", "incumbent_subject"]
)
def test_replay_admission_owns_range_and_candidate_policy(tmp_path: Path, case: str) -> None:
    repo = init_git_repo(tmp_path / "repo")
    baseline = git(repo, "rev-parse", "HEAD")
    candidate = _policy()
    if case in {"candidate_subject", "incumbent_subject"}:
        narrower = policy_text().replace("^fix: .+", "^fix: declared .+")
        baseline = commit_named(
            repo,
            "fix: declared baseline",
            "baseline",
            policy=narrower if case == "incumbent_subject" else policy_text(),
        )
        candidate = commit_policy_from_text(
            narrower if case == "candidate_subject" else policy_text()
        )
    proposed = commit_named(repo, "invalid" if case == "invalid" else "fix: replay", "replay")
    tip = "missing" if case == "unreadable" else proposed
    gaps = integration.validate_replayed_commits(
        repo,
        baseline_commit=baseline,
        proposed_commit=tip,
        policy=commit_policy_from_text("") if case == "absent" else candidate,
    )
    assert gaps == (
        [f"commit_subject_invalid:{proposed}:invalid"]
        if case == "invalid"
        else [f"commit_subject_invalid:{proposed}:fix: replay"]
        if case in {"candidate_subject", "incumbent_subject"}
        else [f"commit_range_unreadable:{baseline}:missing"]
        if case == "unreadable"
        else []
    )
