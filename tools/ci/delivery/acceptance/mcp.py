"""Share real CLI, SDK and MCP conformance between source and installed acceptance."""

import asyncio
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any
from unittest.mock import patch

from fastmcp import Client
from fastmcp.client.transports import StdioTransport

from ethos.adapters.repo.runtime.authority import invoking_build_identity
from ethos.adapters.repo.trust_anchor.filesystem import protect_for_current_identity
from ethos.application.adoption import adopt_repository
from ethos.application.inspection import inspect_repository
from ethos.application.land.operation import land_repository
from ethos.application.plan import plan_repository
from ethos.application.publication.operation import publish_repository
from ethos.application.result_projection import with_repairs
from ethos.application.result_projection import with_runtime
from ethos.repository.release.identity import is_release_build
from ethos.result import EthosResult
from ethos.result import expand_result


def _run(
    command: tuple[str, ...], root: Path, env: dict[str, str]
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=root,
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )


def _signer(target: Path) -> dict[str, str]:
    """Create one trusted SSH signer beside the absent target with installed tools only.

    The installed environment runs this module without the source tree, so it cannot
    share the source-side acceptance helper.
    """
    ssh_keygen = shutil.which("ssh-keygen")
    assert ssh_keygen is not None, "ssh-keygen is required for conformance setup"
    key = target.parent / f"{target.name}-signer"
    trust_root = target.parent / f"{target.name}-trust"
    trust_root.mkdir(mode=0o700)
    anchor = trust_root / "allowed-signers"
    subprocess.run(
        (ssh_keygen, "-q", "-t", "ed25519", "-N", "", "-f", str(key)),
        check=True,
        capture_output=True,
        timeout=30,
    )
    public_key = key.with_suffix(".pub").read_text(encoding="utf-8").strip()
    anchor.write_text(
        f'conformance@example.invalid namespaces="git" {public_key}\n',
        encoding="utf-8",
        newline="\n",
    )
    protect_for_current_identity(trust_root)
    protect_for_current_identity(anchor)
    return {
        "signing_key": str(key.with_suffix(".pub")),
        "trust_anchor": str(anchor),
        "signing_program": ssh_keygen,
    }


def _git(root: Path, git: str, env: dict[str, str], *arguments: str) -> None:
    """Run fixture Git with one credential-free identity and isolated hook policy."""
    result = _run(
        (
            git,
            "-c",
            "user.name=ETHOS Conformance",
            "-c",
            "user.email=conformance@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "-c",
            "core.hooksPath=",
            *arguments,
        ),
        root,
        env,
    )
    assert result.returncode == 0, result.stderr


def _initialize(root: Path, git: str, env: dict[str, str]) -> None:
    root.mkdir()
    _git(root, git, env, "init", "--quiet", "--initial-branch=dev")
    _git(root, git, env, "commit", "--allow-empty", "--quiet", "-m", "initialize conformance")


def _projected(result: EthosResult) -> dict[str, Any]:
    """Return an SDK result as every surface answers it: with its repairs and its build."""
    return with_runtime(with_repairs(result)).to_dict()


async def _call(
    surface: str,
    *,
    client: Client[StdioTransport],
    command: tuple[str, ...],
    root: Path,
    name: str,
    arguments: dict[str, Any],
    env: dict[str, str],
) -> dict[str, Any]:
    if surface == "mcp":
        result = await client.call_tool(name, arguments)
        assert not result.is_error
        assert result.structured_content is not None
        return result.structured_content
    if surface == "sdk":
        operation = {
            "status": inspect_repository,
            "plan": plan_repository,
            "adopt": adopt_repository,
            "land": land_repository,
            "publish": publish_repository,
        }[name]
        return _projected(operation(root, **arguments))
    options: list[str] = []
    for key, value in arguments.items():
        if value is not False:
            options.append("--" + key.replace("_", "-"))
            if value is not True:
                options.append(str(value))
    completed = _run((*command, name, "--root", str(root), "--json", *options), root.parent, env)
    assert completed.returncode in {0, 1}, completed.stderr
    assert not completed.stderr, completed.stderr
    # The installed smoke runs this script without the repository's tools, so it expands a
    # bounded result with the installed package's own reader.
    return expand_result(json.loads(completed.stdout))


def require_planned_files(planned: list[str], *, release: bool) -> None:
    """Require the exact files an adoption plans: its two bindings, and a release's own pin."""
    pin = {".config/mise/config.toml"} if release else set()
    assert set(planned) == {".ethos/profile.toml", "openspec/config.yaml"} | pin, planned


async def _adoption(
    surface: str,
    *,
    command: tuple[str, ...],
    root: Path,
    foreign: Path,
    env: dict[str, str],
    git: str,
) -> None:
    transport = StdioTransport(
        command[0],
        [*command[1:], "mcp", "--root", str(root)],
        cwd=str(root.parent),
        env=env,
        keep_alive=False,
    )
    async with Client(transport, timeout=30) as client:
        tools = {tool.name: tool for tool in await client.list_tools()}
        assert set(tools) == {"status", "plan", "adopt", "land", "publish"}
        for tool in tools.values():
            assert tool.input_schema.get("additionalProperties") is False
            assert not {"root", "actor"} & tool.input_schema.get("properties", {}).keys()
            assert tool.output_schema["type"] == "object"
        for arguments in ({"root": str(foreign)}, {"actor": "foreign"}, {"apply": "true"}):
            rejected = await client.call_tool("adopt", arguments, raise_on_error=False)
            assert rejected.is_error
            assert not (root / ".ethos").exists()
            assert not (foreign / ".ethos").exists()
        preview = await _call(
            "sdk", client=client, command=command, root=root, name="adopt", arguments={}, env=env
        )
        for caller in ("cli", "mcp"):
            assert (
                await _call(
                    caller,
                    client=client,
                    command=command,
                    root=root,
                    name="adopt",
                    arguments={},
                    env=env,
                )
                == preview
            )
        exact = {
            "apply": True,
            "authorize": True,
            "expect_head": preview["data"]["mutation"]["current_head"],
            "expect_plan_digest": preview["data"]["plan_digest"],
        }
        for override in (
            {"authorize": False},
            {"expect_head": "0" * 40},
            {"expect_plan_digest": "0" * 64},
        ):
            denied = await _call(
                "sdk",
                client=client,
                command=command,
                root=root,
                name="adopt",
                arguments=exact | override,
                env=env,
            )
            assert denied["verdict"] == "block"
            for caller in ("cli", "mcp"):
                assert (
                    await _call(
                        caller,
                        client=client,
                        command=command,
                        root=root,
                        name="adopt",
                        arguments=exact | override,
                        env=env,
                    )
                    == denied
                )
            assert not (root / ".ethos").exists()
        applied = await _call(
            surface,
            client=client,
            command=command,
            root=root,
            name="adopt",
            arguments=exact,
            env=env,
        )
        assert applied["verdict"] == "pass"
        assert applied["data"]["applied"] is True
        # Only a release build plans its own pin; the hashes below cover every planned file.
        release = is_release_build(invoking_build_identity())
        require_planned_files(applied["data"]["planned_files"], release=release)
        retained = {
            root / item["path"]: item["content_sha256"] for item in preview["data"]["write_plan"]
        }
        for path, value in retained.items():
            assert hashlib.sha256(path.read_bytes()).hexdigest() == value, str(path)
        before = {path: (path.stat().st_ino, path.stat().st_mtime_ns) for path in retained}
        for caller in ("sdk", "cli", "mcp"):
            stale = await _call(
                caller,
                client=client,
                command=command,
                root=root,
                name="adopt",
                arguments=exact,
                env=env,
            )
            assert stale["verdict"] == "block"
            assert not stale["data"]["applied"]
        assert before == {path: (path.stat().st_ino, path.stat().st_mtime_ns) for path in retained}
    async with Client(transport, timeout=30) as client:
        observed = (await client.call_tool("status")).structured_content
        expected = _projected(inspect_repository(root))
        assert observed == expected, {
            "different_fields": sorted(
                key
                for key in observed.keys() | expected.keys()
                if observed.get(key) != expected.get(key)
            ),
            "mcp_guidance": (observed.get("governance_context") or {}).get("agent_guidance"),
            "sdk_guidance": (expected.get("governance_context") or {}).get("agent_guidance"),
        }
        if surface == "mcp":
            _git(root, git, env, "add", "--", *(str(p.relative_to(root)) for p in retained))
            _git(root, git, env, "commit", "--quiet", "-m", "accept conformance adoption")
            await _observations(client, command, root, env)
        for path, value in retained.items():
            assert hashlib.sha256(path.read_bytes()).hexdigest() == value, str(path)


async def _formation_preview(command: tuple[str, ...], target: Path, env: dict[str, str]) -> None:
    """Compare all installed transports while the selected repository is absent."""
    purpose = "Govern a new repository."
    author_name = "ETHOS Conformance"
    author_email = "conformance@example.invalid"
    signer = _signer(target)
    request = {
        "create": True,
        "starter": "foundation",
        "purpose": purpose,
        "author_name": author_name,
        "author_email": author_email,
        **signer,
    }
    transport = StdioTransport(
        command[0],
        [*command[1:], "mcp", "--root", str(target), "--create-target"],
        cwd=str(target.parent),
        env=env,
        keep_alive=False,
    )
    async with Client(transport, timeout=30) as client:
        with patch.dict(os.environ, env, clear=True):
            expected = with_runtime(
                adopt_repository(
                    target,
                    create=True,
                    starter="foundation",
                    purpose=purpose,
                    author_name=author_name,
                    author_email=author_email,
                    signing_key=signer["signing_key"],
                    trust_anchor=signer["trust_anchor"],
                    signing_program=signer["signing_program"],
                )
            ).to_dict()
        assert expected["verdict"] == "pass", expected
        for surface in ("cli", "mcp"):
            actual = await _call(
                surface,
                client=client,
                command=command,
                root=target,
                name="adopt",
                arguments=request,
                env=env,
            )
            assert actual == expected, {
                "surface": surface,
                "changed_fields": sorted(
                    key for key in actual if actual.get(key) != expected.get(key)
                ),
                "changed_inputs": sorted(
                    key
                    for key in actual.get("data", {}).get("source_inputs", {})
                    if actual["data"]["source_inputs"].get(key)
                    != expected["data"]["source_inputs"].get(key)
                ),
            }


async def _observations(
    client: Client[StdioTransport], command: tuple[str, ...], root: Path, env: dict[str, str]
) -> None:
    """Compare successful planning and live profile failure once across all transports."""
    planning = _projected(plan_repository(root, changed=True))
    assert (planning["verdict"], planning["state"]) == ("pass", "no_changes"), planning
    for caller in ("cli", "mcp"):
        assert (
            await _call(
                caller,
                client=client,
                command=command,
                root=root,
                name="plan",
                arguments={"changed": True},
                env=env,
            )
            == planning
        )
    profile = root / ".ethos/profile.toml"
    original = profile.read_bytes()
    try:
        profile.write_text("not valid TOML [", encoding="utf-8")
        before = profile.read_bytes(), profile.stat().st_ino, profile.stat().st_mtime_ns
        for name in ("status", "plan", "adopt", "land", "publish"):
            refused = await _call(
                "sdk", client=client, command=command, root=root, name=name, arguments={}, env=env
            )
            assert refused["verdict"] == "block"
            code = "adoption_conflict" if name == "adopt" else "repository_profile_invalid"
            assert refused["required_gaps"] == [f"{code}:.ethos/profile.toml"], refused
            for caller in ("cli", "mcp"):
                assert (
                    await _call(
                        caller,
                        client=client,
                        command=command,
                        root=root,
                        name=name,
                        arguments={},
                        env=env,
                    )
                    == refused
                )
        assert (profile.read_bytes(), profile.stat().st_ino, profile.stat().st_mtime_ns) == before
    finally:
        profile.write_bytes(original)


async def _native_failure(
    command: tuple[str, ...], root: Path, git: str, env: dict[str, str]
) -> None:
    """Remove only a private Git locator after initialization; prove recovery on the same server."""
    with tempfile.TemporaryDirectory(prefix="native-git-", dir=root.parent) as directory:
        locator = Path(directory) / "git"
        locator.symlink_to(git)
        isolated = dict(env, PATH=directory)
        transport = StdioTransport(
            command[0],
            [*command[1:], "mcp", "--root", str(root)],
            cwd=str(root.parent),
            env=isolated,
            keep_alive=False,
        )
        async with Client(transport, timeout=30) as client:
            await client.list_tools()
            locator.unlink()
            previous = dict(os.environ)
            try:
                os.environ.clear()
                os.environ.update(isolated)
                for name in ("status", "plan", "adopt", "land", "publish"):
                    expected = await _call(
                        "sdk",
                        client=client,
                        command=command,
                        root=root,
                        name=name,
                        arguments={},
                        env=isolated,
                    )
                    assert expected["verdict"] == "block"
                    assert expected["required_gaps"] == ["git_executable_unavailable"]
                    assert expected["data"]["cwd"] == str(root)
                    for surface in ("cli", "mcp"):
                        assert (
                            await _call(
                                surface,
                                client=client,
                                command=command,
                                root=root,
                                name=name,
                                arguments={},
                                env=isolated,
                            )
                            == expected
                        )
            finally:
                os.environ.clear()
                os.environ.update(previous)
                locator.symlink_to(git)
            observed = (await client.call_tool("adopt")).structured_content
            assert observed == with_runtime(adopt_repository(root)).to_dict()


def verify(command: tuple[str, ...], workspace: Path) -> dict[str, object]:
    """Verify isolated real effects without modifying an existing adopter or product source."""
    git = shutil.which("git")
    assert git is not None, "Git is required for conformance setup"
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    before = dict(os.environ), Path.cwd()
    with tempfile.TemporaryDirectory(prefix="mcp-conformance-", dir=workspace) as directory:
        base = Path(directory)
        foreign = base / "foreign"
        _initialize(foreign, git, env)
        failed = _run(
            (*command, "mcp", "--root", str(foreign)),
            base,
            dict(env, PATH=str(base / "missing-native-tools")),
        )
        assert failed.returncode == 1
        assert not failed.stdout
        assert "install Git" in failed.stderr
        assert "Traceback" not in failed.stderr
        asyncio.run(_formation_preview(command, base / "new-project", env))
        assert not (base / "new-project").exists()
        for surface in ("cli", "sdk", "mcp"):
            root = base / surface
            _initialize(root, git, env)
            asyncio.run(
                _adoption(surface, command=command, root=root, foreign=foreign, env=env, git=git)
            )
        asyncio.run(_native_failure(command, root, git, env))
        assert not (foreign / ".ethos").exists()
    assert (dict(os.environ), Path.cwd()) == before
    return {
        "state": "passed",
        "formation_preview": "passed",
        "mutation_surfaces": ["cli", "sdk", "mcp"],
        "planning_no_changes": "passed",
        "profile_refusal": "passed",
        "native_git_loss": "passed",
        "owned_work_removed": not Path(directory).exists(),
    }


if __name__ == "__main__":
    print(json.dumps(verify((sys.argv[1],), Path(sys.argv[2])), indent=2, sort_keys=True))
