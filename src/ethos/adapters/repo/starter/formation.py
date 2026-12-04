"""Compile and publish an explicitly selected greenfield foundation."""

import hashlib
import json
import os
import shutil
from importlib import metadata
from pathlib import Path
from tempfile import TemporaryDirectory

from ethos.adapters.mutation.lane_lifecycle.candidate_projection import bootstrap_candidate
from ethos.adapters.mutation.lane_lifecycle.start import default_worktree_path
from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.repo.adoption import adoption_plan
from ethos.adapters.repo.attestation_set import record_attestation_once
from ethos.adapters.repo.commit.creation import commit_signer_configuration
from ethos.adapters.repo.commit.creation import create_git_commit
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.hook.observation import hook_runtime_binding
from ethos.adapters.repo.native_effect_attestation import NativeEffect
from ethos.adapters.repo.native_effect_attestation import issue_native_effect
from ethos.adapters.repo.profile import repository_identity
from ethos.adapters.repo.starter.conformance import compose_conforming_starter
from ethos.adapters.repo.starter.conformance import git_init_arguments
from ethos.adapters.repo.starter.conformance import write_paradigm_carriers
from ethos.adapters.repo.trust_anchor.verification import commit_trust_anchor
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.normalization.coercion import string_sequence
from ethos.repository.paradigm.parameters import seconds
from ethos.repository.release.resources import GUIDANCE_RESOURCE
from ethos.repository.release.resources import packaged_resource

# A formed repository starts at a SemVer prerelease, and its changelog from the declared blueprint.
_FIRST_VERSION = "0.1.0-alpha.0\n"


def _first_changelog() -> str:
    """Return the blueprint a formed repository starts from: title, declared sentence, Unreleased."""
    release = load_repository_paradigm().release
    return f"# Changelog\n\n{release.changelog_preamble}\n\n## [Unreleased]\n"


_AGENT_ENTRY = """# Agent Entry

Use the installed ETHOS product: run `ethos status --root . --json` and follow
its current result. Read the reported `agent_guidance.path` for version-matched
operation guidance. OpenSpec owns accepted Change intent; this file grants no
mutation authority.
"""


def _write_version_identity(candidate: Path) -> None:
    """Author a formed repository's first version and changelog, named by the paradigm."""
    release = load_repository_paradigm().release
    (candidate / release.version_file).write_text(_FIRST_VERSION, encoding="utf-8", newline="\n")
    (candidate / release.changelog).write_text(_first_changelog(), encoding="utf-8", newline="\n")


def formation_plan(
    root: Path,
    *,
    purpose: str,
    starter: str,
    author_name: str = "",
    author_email: str = "",
    signing_key: str = "",
    trust_anchor: str = "",
    signing_program: str = "",
    apply: bool = False,
    authorized: bool = False,
    expect_plan_digest: str | None = None,
) -> dict[str, object]:
    """Use one candidate for preview or an exact admitted creation effect.

    ETHOS's Git execution reads no global configuration, so the creator names the
    signer and trust anchor that sign the initial commit and stay in the repository.
    """
    requested = root.absolute()
    try:
        parent = requested.parent.resolve(strict=True)
        parent_info = parent.stat()
    except OSError, RuntimeError:
        return _unavailable(requested, "formation_parent_unsafe")
    target = parent / requested.name
    author = author_name.strip() or os.environ.get("GIT_AUTHOR_NAME", "").strip()
    email = author_email.strip() or os.environ.get("GIT_AUTHOR_EMAIL", "").strip()
    committer = os.environ.get("GIT_COMMITTER_NAME", "").strip() or author
    committer_email = os.environ.get("GIT_COMMITTER_EMAIL", "").strip() or email
    signer, signer_gap = _reviewed_signer(target, signing_key, trust_anchor, signing_program)
    gap = (
        "formation_starter_unavailable"
        if starter not in {"foundation", "python-library"}
        else "formation_purpose_missing"
        if not purpose.strip()
        else "formation_target_exists"
        if requested.exists() or requested.is_symlink() or target.exists() or target.is_symlink()
        else "formation_parent_unsafe"
        if not parent.is_dir()
        else "formation_git_identity_missing"
        if not all((author, email, committer, committer_email))
        else signer_gap
    )
    if gap:
        return _unavailable(target, gap)
    guide = packaged_resource(GUIDANCE_RESOURCE)
    try:
        guidance_digest = hashlib.sha256(guide.read_bytes()).hexdigest()
        with TemporaryDirectory(prefix=".ethos-preview-", dir=parent) as temporary:
            candidate = Path(temporary) / target.name
            candidate.mkdir()
            binding = adoption_plan(candidate, apply=True)
            if binding["verdict"] != "pass" or binding["applied"] is not True:
                result: dict[str, object] = {
                    "verdict": binding["verdict"],
                    "required_gaps": list(string_sequence(binding.get("required_gaps"))),
                    "root": str(target),
                    "planned_files": [],
                }
            else:
                policy = load_branch_role_policy(candidate)
                candidate_path = default_worktree_path(target, policy.candidate_branch)
                if candidate_path.exists() or candidate_path.is_symlink():
                    return _unavailable(target, "formation_candidate_path_exists") | {
                        "candidate_worktree_path": str(candidate_path)
                    }
                (candidate / "README.md").write_text(
                    f"# {target.name}\n\n{purpose.strip()}\n", encoding="utf-8", newline="\n"
                )
                (candidate / "AGENTS.md").write_text(_AGENT_ENTRY, encoding="utf-8", newline="\n")
                _write_version_identity(candidate)
                write_paradigm_carriers(candidate)
                outputs, starter_outputs, gaps, starter_gap, detail = compose_conforming_starter(
                    candidate, starter, purpose.strip()
                )
                if starter_gap:
                    return _unavailable(target, starter_gap, detail=detail)
                paths = sorted(outputs)
                sources = {
                    "starter": starter,
                    "product_version": metadata.version("ethos"),
                    "guidance_sha256": guidance_digest,
                    "adoption_plan_digest": str(binding["plan_digest"]),
                    **(
                        {
                            "starter_generator": "uv",
                            "starter_generator_version": metadata.version("uv"),
                        }
                        if starter == "python-library"
                        else {}
                    ),
                    "author_name": author,
                    "author_email": email,
                    "committer_name": committer,
                    "committer_email": committer_email,
                    **signer,
                    "parent_device": str(parent_info.st_dev),
                    "parent_inode": str(parent_info.st_ino),
                }
                digest = hashlib.sha256(
                    json.dumps(
                        {
                            "root": str(target),
                            "candidate_worktree_path": str(candidate_path),
                            "sources": sources,
                            "outputs": outputs,
                            "starter_outputs": starter_outputs,
                        },
                        sort_keys=True,
                    ).encode()
                ).hexdigest()
                report: dict[str, object] = {
                    "verdict": "pass",
                    "state": "planned",
                    "required_gaps": [],
                    "root": str(target),
                    "candidate_worktree_path": str(candidate_path),
                    "planned_files": paths,
                    "write_plan": [
                        {"path": path, "content_sha256": outputs[path]} for path in paths
                    ],
                    "source_inputs": sources,
                    "starter_outputs": starter_outputs,
                    "paradigm_gaps": gaps,
                    "plan_digest": digest,
                    "applied": False,
                }
                effect_gap = (
                    "authorization_required"
                    if apply and not authorized
                    else "formation_plan_digest_mismatch"
                    if apply and expect_plan_digest != digest
                    else ""
                )
                if effect_gap:
                    result = _refuse(report, effect_gap)
                elif apply:
                    result = _publish(
                        candidate,
                        target=target,
                        requested_parent=requested.parent,
                        candidate_path=candidate_path,
                        report=report,
                        outputs=outputs,
                        starter_outputs=starter_outputs,
                        sources=sources,
                    )
                else:
                    result = report
    except OSError as error:
        return _unavailable(target, "formation_observation_unavailable", detail=str(error))
    else:
        return result


def _reviewed_signer(
    target: Path, signing_key: str, trust_anchor: str, signing_program: str
) -> tuple[dict[str, str], str]:
    """Check the creator's signer under the lifecycle commit rules and bind its bytes."""
    key, anchor, program = signing_key.strip(), trust_anchor.strip(), signing_program.strip()
    if not (key and anchor):
        return {}, "formation_commit_signer_missing"
    _settings, gap = commit_signer_configuration(key, program)
    _resolved, anchor_gaps = commit_trust_anchor(target, anchor)
    if gap or anchor_gaps:
        return {}, gap or anchor_gaps[0]
    return {
        "signing_key": key,
        "signing_key_sha256": hashlib.sha256(Path(key).read_bytes()).hexdigest(),
        "signing_program": program,
        "trust_anchor": anchor,
        "trust_anchor_sha256": hashlib.sha256(Path(anchor).read_bytes()).hexdigest(),
    }, ""


def _publish(
    candidate: Path,
    *,
    target: Path,
    requested_parent: Path,
    candidate_path: Path,
    report: dict[str, object],
    outputs: dict[str, str],
    starter_outputs: dict[str, str],
    sources: dict[str, str],
) -> dict[str, object]:
    """Publish one staged Git repository, then activate its installed runtime."""
    head, gap, detail = _prepare_history(candidate, outputs, starter_outputs, sources)
    if gap:
        return _refuse(report, gap, detail=detail)
    try:
        current_parent = requested_parent.resolve(strict=True)
        info = current_parent.stat()
    except OSError, RuntimeError:
        return _refuse(report, "formation_parent_changed")
    if (
        current_parent != target.parent
        or str(info.st_dev) != sources["parent_device"]
        or str(info.st_ino) != sources["parent_inode"]
    ):
        return _refuse(report, "formation_parent_changed")
    if target.exists() or target.is_symlink():
        return _refuse(report, "formation_target_exists")
    try:
        shutil.copytree(candidate, target, dirs_exist_ok=False)
    except OSError as error:
        return _uncertain(report, target, "formation_copy_observation_required", str(error))
    return _activate(target, candidate_path, report, outputs, head)


def _prepare_history(
    candidate: Path,
    outputs: dict[str, str],
    starter_outputs: dict[str, str],
    sources: dict[str, str],
) -> tuple[str, str, str]:
    """Create one author-attributed initial commit, signed by the reviewed signer, in scratch."""
    identity = {
        "GIT_AUTHOR_NAME": sources["author_name"],
        "GIT_AUTHOR_EMAIL": sources["author_email"],
        "GIT_COMMITTER_NAME": sources["committer_name"],
        "GIT_COMMITTER_EMAIL": sources["committer_email"],
    }
    signer = (
        ("gpg.format", "ssh"),
        ("user.signingkey", sources["signing_key"]),
        ("gpg.ssh.allowedSignersFile", sources["trust_anchor"]),
        ("commit.gpgsign", "true"),
        *((("gpg.ssh.program", sources["signing_program"]),) if sources["signing_program"] else ()),
    )
    tree = ""
    for args, gap in (
        (
            git_init_arguments(),
            "formation_git_init_failed",
        ),
        *(
            (("config", "--local", name, value), "formation_git_init_failed")
            for name, value in signer
        ),
        (("add", "--", *outputs), "formation_git_add_failed"),
        (("write-tree",), "formation_git_commit_failed"),
    ):
        result = run_git(candidate, *args, check=False, env=identity, timeout=seconds("git"))
        if result.returncode:
            return "", gap, result.stderr.strip()
        tree = result.stdout.strip()
    # The shared creator signs the root commit and verifies it against the reviewed anchor.
    try:
        created = create_git_commit(
            candidate,
            tree=tree,
            parent=None,
            message="chore: initialize project",
            environment=identity,
        )
    except OutcomeError as error:
        return "", "formation_git_commit_failed", " ".join(error.outcome.gaps)
    head = created.stdout.strip() if not created.returncode else ""
    if (
        not head
        or run_git(
            candidate, "update-ref", "refs/heads/dev", head, "", check=False, timeout=seconds("git")
        ).returncode
    ):
        return "", "formation_git_commit_failed", str(created.stderr or "").strip()
    try:
        effect = NativeEffect(
            predicate="effect:starter-formation",
            operation="starter.form",
            command=("ethos", "adopt", "--create", "--starter", sources["starter"]),
            subject={"head": head, "starter": sources["starter"]},
            before={
                "sources": {
                    key: sources[key]
                    for key in (
                        "starter",
                        "product_version",
                        "starter_generator",
                        "starter_generator_version",
                    )
                    if key in sources
                }
            },
            after={
                "head": head,
                "starter_outputs": starter_outputs,
                "all_outputs": outputs,
            },
        )
        record_attestation_once(
            candidate,
            issue_native_effect(
                candidate,
                effect=effect,
                state="applied",
                commitment_digest=None,
                repository_id=repository_identity(candidate),
            ),
        )
    except (OSError, ValueError) as error:
        return "", "formation_attestation_failed", str(error)
    return head, "", ""


def _activate(
    target: Path,
    candidate_path: Path,
    report: dict[str, object],
    outputs: dict[str, str],
    head: str,
) -> dict[str, object]:
    """Observe copied bytes, then delegate candidate and runtime activation."""
    try:
        current = run_git(
            target, "rev-parse", "HEAD", check=False, timeout=seconds("git")
        ).stdout.strip()
        unchanged = all(
            (target / path).is_file()
            and hashlib.sha256((target / path).read_bytes()).hexdigest() == digest
            for path, digest in outputs.items()
        )
        if current != head or not unchanged:
            return _uncertain(report, target, "formation_postimage_mismatch")
        candidate = bootstrap_candidate(
            root=target, path=candidate_path, expect_head=head, apply=True
        )
        if candidate.get("verdict") != "pass" or candidate.get("state") != "bootstrapped":
            return _uncertain(
                report,
                target,
                "formation_candidate_observation_required",
                ", ".join(string_sequence(candidate.get("required_gaps"))),
            )
        runtime = hook_runtime_binding(target)
        if not runtime["current"] or runtime["required_gaps"]:
            return _uncertain(report, target, "formation_runtime_observation_required")
    except (OSError, ProcessExecutionError, RuntimeError, ValueError) as error:
        return _uncertain(report, target, "formation_effect_observation_required", str(error))
    return report | {
        "state": "applied",
        "applied": True,
        "effect": {
            "root": str(target),
            "head": head,
            "candidate_worktree_path": str(candidate_path),
            "runtime_current": True,
        },
    }


def _refuse(report: dict[str, object], gap: str, *, detail: str = "") -> dict[str, object]:
    return report | {
        "verdict": "block",
        "state": "blocked",
        "required_gaps": [gap],
        "detail": detail,
    }


def _uncertain(
    report: dict[str, object], target: Path, gap: str, detail: str = ""
) -> dict[str, object]:
    return report | {
        "verdict": "unknown",
        "state": "unknown",
        "required_gaps": [gap],
        "effect": {"root": str(target), "target_present": target.exists()},
        "detail": detail,
    }


def _unavailable(target: Path, gap: str, *, detail: str = "") -> dict[str, object]:
    return {
        "verdict": "unknown" if gap == "formation_observation_unavailable" else "block",
        "required_gaps": [gap],
        "root": str(target),
        "planned_files": [],
        "detail": detail,
    }
