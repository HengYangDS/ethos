"""Create repository commits through the compiled subject grammar and SSH signature."""

import os
import shlex
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Any
from typing import cast

from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.process import run_command
from ethos.adapters.repo.commit.admission import commit_message_gaps
from ethos.adapters.repo.commit.admission import commit_policy_for_revision
from ethos.adapters.repo.commit.admission import commit_policy_report
from ethos.adapters.repo.commit.admission import commit_subject_gap
from ethos.adapters.repo.commit.admission import effective_identity
from ethos.adapters.repo.commit.admission import prospective_identity_gaps
from ethos.adapters.repo.git import committed_file_text
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_object import commit_payload
from ethos.adapters.repo.git_object import observe_commit
from ethos.contracts.outcome import refusal
from ethos.contracts.paradigm.declaration import binding_path
from ethos.repository.paradigm.parameters import seconds
from ethos.repository.policy.commit import commit_policy_from_text

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Mapping

    from ethos.contracts.verdict import Verdict


def _config(root: Path, name: str) -> str:
    """Read one effective signing value without command overlays."""
    environment = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    environment.update(
        {
            key: os.environ[key]
            for key in ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM")
            if key in os.environ
        }
    )
    git = shutil.which("git", path=environment.get("PATH"))
    if git is None:
        return ""
    completed = subprocess.run(
        (str(Path(git).absolute()), "config", "--get", name),
        cwd=root,
        check=False,
        encoding="utf-8",
        capture_output=True,
        env=environment | {"LC_ALL": "C", "GIT_NO_REPLACE_OBJECTS": "1"},
        shell=False,
    )
    return completed.stdout.strip() if completed.returncode == 0 else ""


def _local_signing_key(root: Path) -> str:
    """Read the local signing-key setting that every lifecycle signer uses."""
    signing = run_git(root, "config", "--local", "--get", "user.signingkey", check=False)
    return "" if signing.returncode else signing.stdout.strip()


def _signer_public_key(signing_key: str) -> tuple[str, str]:
    """Return the SSH public key that one absolute signing-key path holds, or its gap."""
    key = Path(signing_key)
    if not signing_key or not key.is_absolute() or not key.is_file():
        return "", "git_effect_signing_key_invalid"
    public_key = key.read_text(encoding="utf-8").strip()
    if not public_key.startswith(("ssh-ed25519 ", "ssh-rsa ", "ecdsa-sha2-")):
        return "", "git_effect_signing_key_invalid"
    return public_key, ""


def commit_signer_public_key(root: Path) -> tuple[str, str]:
    """Return the local lifecycle signer's SSH public key, or its gap."""
    return _signer_public_key(_local_signing_key(root))


def commit_signer_configuration(
    signing_key: str, program: str
) -> tuple[tuple[tuple[str, str], ...], str]:
    """Validate one SSH signer and return its explicit Git settings, or its gap."""
    public_key, gap = _signer_public_key(signing_key)
    if gap:
        return (), gap
    if not program:
        return (("user.signingkey", f"key::{public_key}"),), ""
    signer = Path(program)
    if not signer.is_absolute() or not signer.is_file() or not os.access(signer, os.X_OK):
        return (), "git_effect_signing_program_invalid"
    return (
        ("gpg.ssh.program", signer.as_posix()),
        ("user.signingkey", Path(signing_key).as_posix()),
    ), ""


def commit_environment(root: Path, environment: Mapping[str, str] | None) -> dict[str, str]:
    """Return the explicit Git configuration for one required signed commit."""
    bound = dict(environment or {})
    signer, gap = commit_signer_configuration(
        _local_signing_key(root), _config(root, "gpg.ssh.program")
    )
    if gap:
        raise ValueError(gap)
    count = int(bound.get("GIT_CONFIG_COUNT", "0"))
    for name, value in (("commit.gpgSign", "true"), ("gpg.format", "ssh"), *signer):
        bound[f"GIT_CONFIG_KEY_{count}"] = name
        bound[f"GIT_CONFIG_VALUE_{count}"] = value
        count += 1
    bound["GIT_CONFIG_COUNT"] = str(count)
    return bound


def commit_signer_gaps(root: Path) -> list[str]:
    """Observe the local signer of every lifecycle commit without signing anything."""
    try:
        commit_environment(root, None)
    except ValueError as error:
        return [str(error)]
    return []


def commit_signer_action(root: Path, gap: str) -> str:
    """Name the local setting that repairs one lifecycle signer gap."""
    setting = (
        "gpg.ssh.program <absolute-executable>"
        if gap == "git_effect_signing_program_invalid"
        else "user.signingkey <absolute-ssh-public-key>"
    )
    return f"git -C {shlex.quote(str(root))} config --local {setting}"


def create_git_commit(
    root: Path,
    *,
    tree: str,
    parent: str | None,
    message: str,
    additional_parents: tuple[str, ...] = (),
    environment: Mapping[str, str] | None = None,
    runner: Callable[..., Any] = run_git,
) -> subprocess.CompletedProcess[str]:
    """Create and verify one signed commit object under the repository commit policy.

    A root commit, such as a formed repository's first, has no parent. Git's own failure returns
    its completed process; a created object that the policy refuses raises every refusal gap.
    """
    parents = (*(() if parent is None else (parent,)), *additional_parents)
    policies = tuple(
        dict.fromkeys(commit_policy_for_revision(root, revision) for revision in (*parents, tree))
    )
    for policy in policies:
        if gaps := commit_message_gaps(policy, message):
            raise refusal(*gaps)
        if gaps := prospective_identity_gaps(root, policy, environment=dict(environment or {})):
            raise refusal(*gaps)
    completed = runner(
        root,
        "commit-tree",
        "-S",
        tree,
        *(argument for revision in parents for argument in ("-p", revision)),
        "-m",
        message,
        check=False,
        env=commit_environment(root, environment),
    )
    if completed.returncode:
        return completed
    revision = completed.stdout.strip()
    gaps = (
        [
            gap
            for policy in policies
            for gap in cast(
                "list[str]",
                commit_policy_report(root, policy, revision, verify_trust=True)["required_gaps"],
            )
        ]
        if revision
        else ["git_effect_signed_commit_missing"]
    )
    if gaps:
        raise refusal(*gaps)
    return completed


def create_signed_replacement(root: Path, revision: str) -> str:
    """Create a trusted signature-only object without moving any repository ref."""
    source = observe_commit(root, revision)
    signature = source.get("signature")
    if source["verdict"] != "pass" or not isinstance(signature, dict) or signature["present"]:
        error = "signature_repair_source_not_unsigned"
        raise ValueError(error)
    policy = commit_policy_from_text(committed_file_text(root, revision, binding_path("workspace")))
    if gap := commit_subject_gap(policy, str(source["subject"]), revision=revision):
        raise ValueError(gap)
    payload = commit_payload(root, revision)
    _header, separator, _message = payload.partition(b"\n\n")
    if not separator:
        error = "signature_repair_payload_unavailable"
        raise ValueError(error)
    replacement = create_signed_payload(root, payload)
    validation_verdict: Verdict = "block"
    try:
        gaps = (
            cast(
                "list[str]",
                commit_policy_report(root, policy, replacement, verify_trust=True)["required_gaps"],
            )
            if commit_payload(root, replacement) == payload
            else ["signature_repair_payload_changed"]
        )
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        gaps = [str(error)]
        validation_verdict = "unknown"
    if gaps:
        raise ProcessExecutionError(
            gaps[0],
            reason="signature_repair_object_validation_failed",
            cwd=str(root),
            cause=gaps[0],
            observation={
                "replacement": replacement,
                "refs_changed": False,
                "validation_verdict": validation_verdict,
                "required_gaps": list(gaps),
            },
            verdict=validation_verdict,
        )
    return replacement


def create_signed_payload(root: Path, payload: bytes) -> str:
    """Sign exact validated commit payload bytes without moving a reference."""
    header, separator, message = payload.partition(b"\n\n")
    if not separator or any(
        line.startswith((b"gpgsig ", b"gpgsig-sha256 ")) for line in header.split(b"\n")
    ):
        error = "signature_repair_payload_invalid"
        raise ValueError(error)
    armor = _sign_payload(root, payload)
    object_format = run_git(root, "rev-parse", "--show-object-format").stdout.strip()
    signature_header = b"gpgsig-sha256" if object_format == "sha256" else b"gpgsig"
    signed = (
        header
        + b"\n"
        + signature_header
        + b" "
        + armor.replace(b"\n", b"\n ")
        + separator
        + message
    )
    created = run_git(
        root,
        "hash-object",
        "-w",
        "-t",
        "commit",
        "--stdin",
        stdin=signed,
        text=False,
        check=False,
    )
    if created.returncode:
        error = "signature_repair_object_failed:" + created.stderr.decode(errors="replace")
        raise ValueError(error)
    return created.stdout.decode("ascii").strip()


def configured_signer_fingerprint(root: Path) -> str:
    """Observe the selected public-key fingerprint with native OpenSSH, without signing."""
    commit_environment(root, None)
    public = _local_signing_key(root)
    executable = shutil.which("ssh-keygen")
    if not executable:
        gap = "git_effect_signing_program_invalid"
        raise ValueError(gap)
    observed = run_command(root, (executable, "-lf", public), timeout=seconds("probe"))
    fields = observed.stdout.split()
    if observed.returncode or len(fields) < 2 or not fields[1].startswith("SHA256:"):
        gap = "git_effect_signing_key_invalid"
        raise ValueError(gap)
    return fields[1]


def _sign_payload(root: Path, payload: bytes) -> bytes:
    """Use Git's configured OpenSSH signing protocol on exact payload bytes."""
    environment = commit_environment(root, None)
    configuration = {
        environment[f"GIT_CONFIG_KEY_{i}"]: environment[f"GIT_CONFIG_VALUE_{i}"]
        for i in range(int(environment["GIT_CONFIG_COUNT"]))
    }
    program = configuration.get("gpg.ssh.program") or shutil.which("ssh-keygen")
    if not program:
        error = "git_effect_signing_program_invalid"
        raise ValueError(error)
    with tempfile.TemporaryDirectory(prefix="ethos-signature-", dir=git_common_dir(root)) as tmp:
        directory = Path(tmp)
        key = configuration["user.signingkey"]
        inline = key.startswith("key::")
        if inline:
            public = directory / "signer.pub"
            public.write_text(key.removeprefix("key::"), encoding="utf-8")
            key = public.as_posix()
        material = directory / "payload"
        material.write_bytes(payload)
        result = run_command(
            root,
            (
                program,
                "-Y",
                "sign",
                "-n",
                "git",
                "-f",
                key,
                *(("-U",) if inline else ()),
                str(material),
            ),
            text=False,
            timeout=seconds("tool"),
            env={"GIT_TERMINAL_PROMPT": "0", "SSH_ASKPASS_REQUIRE": "never"},
            remove_env_prefixes=("GIT_",),
        )
        if result.returncode:
            error = "signature_repair_signing_failed:" + result.stderr.decode(errors="replace")
            raise ValueError(error)
        return material.with_suffix(".sig").read_bytes().replace(b"\r\n", b"\n").rstrip(b"\n")


def _new_tagger(root: Path) -> str:
    """Read the tagger line of a new tag, refusing the `Name <>` Git writes for an empty email."""
    if (identity := effective_identity(root, "committer")) is None:
        message = "release_tag_tagger_identity_unavailable"
        raise ValueError(message)
    name, email, time = identity
    return f"{name} <{email}> {time}"


def create_signed_tag(
    root: Path,
    *,
    name: str,
    head: str,
    staging: Path,
    tagger: str = "",
    message: str = "",
) -> str:
    """Prepare one recoverable native tag without moving refs in the source repository.

    The caller holds the request lock and retains this owned object store until
    the exact effect plan is durable. An interrupted signer is never replayed. A re-tag passes
    the original `tagger` line and `message`, so only the target and the signature change.
    """
    if run_git(root, "check-ref-format", f"refs/tags/{name}", check=False).returncode:
        message = "release_tag_name_invalid"
        raise ValueError(message)
    environment = commit_environment(root, None)
    object_format = run_git(root, "rev-parse", "--show-object-format").stdout.strip()
    objects = run_git(
        root, "rev-parse", "--path-format=absolute", "--git-path", "objects"
    ).stdout.strip()
    if staging.is_symlink():
        message = "release_signing_path_unsafe"
        raise ValueError(message)
    if not staging.exists():
        staging.mkdir(mode=0o700)
    run_git(staging, "init", "--bare", "--template=", f"--object-format={object_format}")
    (staging / "objects/info/alternates").write_bytes((objects + "\n").encode("utf-8"))
    selected = run_git(staging, "rev-parse", "--verify", f"refs/tags/{name}", check=False)
    if selected.returncode:
        attempt = staging / "signing"
        if attempt.exists():
            message = "release_tag_signing_outcome_unknown"
            raise ValueError(message)
        if not tagger:  # a re-tag keeps its original line
            tagger = _new_tagger(root)
        identity, timestamp, timezone = tagger.rsplit(" ", 2)
        user_name, user_email = identity.rsplit(" <", 1)
        for key, value in (("user.name", user_name), ("user.email", user_email.removesuffix(">"))):
            run_git(staging, "config", key, value)
        with attempt.open("x", encoding="utf-8") as stream:
            stream.write(tagger + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        completed = run_git(
            staging,
            "tag",
            "-s",
            "--cleanup=verbatim",
            "-F",
            "-",
            name,
            head,
            stdin=message or f"Release {name}\n",
            env={
                **environment,
                "GIT_COMMITTER_NAME": user_name,
                "GIT_COMMITTER_EMAIL": user_email.removesuffix(">"),
                "GIT_COMMITTER_DATE": f"{timestamp} {timezone}",
            },
            check=False,
            timeout=seconds("git"),
        )
        if completed.returncode:
            raise ValueError("release_tag_signing_failed:" + completed.stderr.strip())
    oid = run_git(staging, "rev-parse", f"refs/tags/{name}").stdout.strip()
    raw = run_git(staging, "cat-file", "tag", oid, text=False).stdout
    written = run_git(root, "hash-object", "-w", "-t", "tag", "--stdin", stdin=raw, text=False)
    if written.stdout.decode().strip() != oid:
        message = "release_tag_object_identity_mismatch"
        raise ValueError(message)
    return oid
