"""Check native MCP binding, validation and synchronous effect drainage."""

import asyncio
import os
import threading
from contextlib import suppress

import pytest
from fastmcp import Client

import ethos.adapters.mutation.lane_lifecycle.candidate_projection as candidate_projection
import ethos.application.result_projection as result_projection
from ethos.adapters.holder_identity import PROCESS_ABSENT
from ethos.adapters.holder_identity import PROCESS_READ
from ethos.adapters.holder_identity import PROCESS_UNREADABLE
from ethos.adapters.holder_identity import HolderIdentity
from ethos.adapters.holder_identity import ProcessEntry
from ethos.adapters.holder_identity import ProcessRead
from ethos.application.adoption import adopt_repository
from ethos.application.caller import IDENTITY_UNREADABLE
from ethos.application.caller import BoundCaller
from ethos.application.result_projection import with_runtime
from ethos.contracts.codes.gaps import gap_code
from ethos.surface.mcp.server import create_server
from tests.support.fixture_signer import fixture_signer_inputs
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import prepared_work_lane
from tests.support.lifecycle_cases import OBSERVED_STARTED
from tests.support.runtime_scenarios import install_fixture_hook_runtime


@pytest.mark.parametrize("timeout", [0.0, -1.0, float("inf"), float("nan")])
def test_mcp_rejects_unbounded_or_nonpositive_deadlines(tmp_path, timeout):
    """No transport starts with a deadline that cannot bound its work."""
    with pytest.raises(ValueError, match="finite and positive"):
        create_server(tmp_path / "absent", create_target=True, timeout_seconds=timeout)
    assert not (tmp_path / "absent").exists()


@pytest.mark.parametrize("parent_kind", ["missing", "file"])
def test_mcp_formation_requires_an_existing_directory_parent(tmp_path, parent_kind):
    """An absent parent or file parent cannot redirect formation effects."""
    parent = tmp_path / "parent"
    if parent_kind == "file":
        parent.write_text("foreign\n", encoding="utf-8")
    target = parent / "new-project"
    with pytest.raises(ValueError, match="formation_parent_unsafe"):
        create_server(target, create_target=True)
    assert not target.exists()


def test_bound_tools_reject_spoofing_and_preserve_results(tmp_path, monkeypatch):
    root = init_git_repo(tmp_path / "bound")
    monkeypatch.setenv("ETHOS_ACTOR", "bound-actor")
    server = create_server(root)
    assert "Read status" in server.instructions

    async def exercise():
        async with Client(server) as client:
            tools = {tool.name: tool for tool in await client.list_tools()}
            assert set(tools) == {"status", "plan", "adopt", "land", "publish"}
            for tool in tools.values():
                assert tool.input_schema["additionalProperties"] is False
                assert not {"root", "actor"} & tool.input_schema.get("properties", {}).keys()
                assert tool.output_schema["type"] == "object"
            # A rejected call leaves every file as it was, checked after each call so a write
            # that a later step removes cannot hide inside the batch.
            for arguments in ({"root": str(tmp_path)}, {"actor": "other"}, {"apply": "true"}):
                for name in ("adopt", "land", "publish"):
                    before = sorted(path.relative_to(root).as_posix() for path in root.rglob("*"))
                    result = await client.call_tool(name, arguments, raise_on_error=False)
                    assert result.is_error
                    after = sorted(path.relative_to(root).as_posix() for path in root.rglob("*"))
                    assert after == before
            observed = await client.call_tool("adopt")
            assert observed.structured_content == with_runtime(adopt_repository(root)).to_dict()
            evolution = await client.call_tool(
                "adopt", {"evolve_starter": True, "purpose": "Revised project purpose"}
            )
            assert (
                evolution.structured_content
                == with_runtime(
                    adopt_repository(root, evolve_starter=True, purpose="Revised project purpose")
                ).to_dict()
            )
            monkeypatch.setenv("ETHOS_ACTOR", "changed-actor")
            for name in ("adopt", "land", "publish"):
                rejected = await client.call_tool(name, raise_on_error=False)
                assert rejected.is_error
                assert not (root / ".ethos").exists()

    asyncio.run(exercise())


def test_a_served_refusal_names_the_registered_repair(tmp_path, monkeypatch) -> None:
    """The server returns the same repair notes as the CLI, one for each listed code."""
    root = init_git_repo(tmp_path / "bound")
    monkeypatch.setenv("ETHOS_ACTOR", "bound-actor")
    monkeypatch.setattr(result_projection, "repair_for", lambda _gap: "take this step")
    server = create_server(root)

    async def landing():
        async with Client(server) as client:
            return (await client.call_tool("land", raise_on_error=False)).structured_content

    served = asyncio.run(landing())
    codes = dict.fromkeys(gap_code(gap) for gap in served["required_gaps"])
    notes = [item for item in served["diagnostics"] if item.get("kind") == "repair"]
    assert codes
    assert notes == [
        {"severity": "note", "kind": "repair", "code": code, "message": "take this step"}
        for code in codes
    ]


_ANCHOR_STARTED = OBSERVED_STARTED


def _anchor_entry(pid: int, started: str) -> ProcessEntry:
    """Return the process-table entry the guard reads for a bound session anchor."""
    return ProcessEntry(pid=pid, parent=1, started=started, name="claude")


def _anchor_read(monkeypatch: pytest.MonkeyPatch, read: ProcessRead) -> None:
    """Answer every anchor read with one result of the platform reader."""
    monkeypatch.setattr(
        "ethos.adapters.holder_identity._read_process", lambda _pid, **_options: read
    )


def test_bound_tools_reject_a_changed_lineage(tmp_path, monkeypatch):
    """A server whose session anchor no longer holds its identity refuses to act."""
    root = init_git_repo(tmp_path / "bound")
    monkeypatch.setenv("ETHOS_ACTOR", "bound-actor")
    anchor = HolderIdentity("claude", "local_bound", 4242, _ANCHOR_STARTED)
    monkeypatch.setattr("ethos.application.caller.holder_identity", lambda: anchor)
    _anchor_read(monkeypatch, ProcessRead(PROCESS_READ, _anchor_entry(4242, _ANCHOR_STARTED)))
    server = create_server(root)
    entered: list[str] = []

    @server.tool
    def probe() -> dict[str, bool]:
        entered.append("probe")
        return {"entered": True}

    async def exercise():
        async with Client(server) as client:
            assert not (await client.call_tool("status")).is_error
            _anchor_read(
                monkeypatch,
                ProcessRead(PROCESS_READ, _anchor_entry(4242, "Fri Dec 11 21:00:00 2026")),
            )
            rejected = await client.call_tool("adopt", raise_on_error=False)
            assert rejected.is_error
            assert "identity changed" in str(rejected.content)
            # A changed anchor is repaired by a restart, so the refusal says so.
            assert "restart" in str(rejected.content)
            refused_probe = await client.call_tool("probe", raise_on_error=False)
            assert refused_probe.is_error
            assert entered == []

    asyncio.run(exercise())


def test_bound_tools_name_an_unreadable_anchor_without_prescribing_a_restart(tmp_path, monkeypatch):
    """A read that failed refuses the call and says a restart does not change the read."""
    root = init_git_repo(tmp_path / "bound")
    monkeypatch.setenv("ETHOS_ACTOR", "bound-actor")
    anchor = HolderIdentity("claude", "local_bound", 4242, _ANCHOR_STARTED)
    monkeypatch.setattr("ethos.application.caller.holder_identity", lambda: anchor)
    _anchor_read(monkeypatch, ProcessRead(PROCESS_UNREADABLE))
    server = create_server(root)

    async def exercise():
        async with Client(server) as client:
            rejected = await client.call_tool("adopt", raise_on_error=False)
            assert rejected.is_error
            assert "identity unreadable" in str(rejected.content)
            assert "restart does not change" in str(rejected.content)
            # A refusal is answered before dispatch, so it creates nothing either.
            assert not (root / ".ethos").exists()

    asyncio.run(exercise())


def test_bound_tools_name_a_dead_anchor_with_the_restart_that_repairs_it(tmp_path, monkeypatch):
    """A session whose anchor process exited is a changed anchor, which a restart repairs."""
    root = init_git_repo(tmp_path / "bound")
    monkeypatch.setenv("ETHOS_ACTOR", "bound-actor")
    anchor = HolderIdentity("claude", "local_bound", 4242, _ANCHOR_STARTED)
    monkeypatch.setattr("ethos.application.caller.holder_identity", lambda: anchor)
    _anchor_read(monkeypatch, ProcessRead(PROCESS_ABSENT))
    server = create_server(root)

    async def exercise():
        async with Client(server) as client:
            rejected = await client.call_tool("adopt", raise_on_error=False)
            assert rejected.is_error
            assert "identity changed" in str(rejected.content)
            assert "restart" in str(rejected.content)
            assert "does not change" not in str(rejected.content)

    asyncio.run(exercise())


def test_a_bound_caller_admits_a_declared_identity_and_refuses_a_failed_read(monkeypatch):
    """The declared basis passes on its label; a bind whose own read failed never does."""
    monkeypatch.setenv("ETHOS_ACTOR", "bound-actor")
    assert BoundCaller("bound-actor", HolderIdentity()).mismatch() == ""
    assert BoundCaller("bound-actor", HolderIdentity(unavailable=True)).mismatch() == (
        IDENTITY_UNREADABLE
    )


def test_selection_tools_bind_an_explicit_change_for_one_call(tmp_path, monkeypatch):
    """MCP status, plan and land accept `change`, and no selection outlives its call."""
    work = prepared_work_lane(tmp_path).worktree
    monkeypatch.setenv("ETHOS_ACTOR", "agent:test:case:agent-test")
    server = create_server(work)

    async def exercise():
        async with Client(server) as client:
            tools = {
                tool.name: tool.input_schema["properties"] for tool in await client.list_tools()
            }
            assert all("change" in tools[name] for name in ("status", "plan", "land"))
            selected = await client.call_tool("status", {"change": "missing"})
            assert "ETHOS_CHANGE" not in os.environ
            return selected.structured_content, (
                await client.call_tool("status")
            ).structured_content

    selected, inferred = asyncio.run(exercise())
    assert "openspec_requested_change_missing:missing" in selected["required_gaps"]
    assert not any(gap.endswith(":missing") for gap in inferred["required_gaps"])


def test_absent_target_mcp_stays_bound_through_formation(tmp_path, monkeypatch):
    """Explicit formation binding admits one absent target without a root override."""
    target = tmp_path / "new-project"
    monkeypatch.setenv("ETHOS_ACTOR", "agent:test:case:formation")
    with pytest.raises(ValueError, match="mcp_root_unavailable"):
        create_server(target)
    monkeypatch.setattr(
        candidate_projection, "install_hook_launchers", install_fixture_hook_runtime
    )
    server = create_server(target, create_target=True)
    assert "Preview adopt with create=true" in server.instructions
    assert "Read status" not in server.instructions

    async def exercise():
        request = {
            "create": True,
            "starter": "foundation",
            "purpose": "Govern a new repository.",
            "author_name": "Test Contributor",
            "author_email": "test@example.invalid",
            **fixture_signer_inputs(),
        }
        async with Client(server) as client:
            preview = (await client.call_tool("adopt", request)).structured_content
            assert preview["verdict"] == "pass"
            assert not target.exists()
            applied = (
                await client.call_tool(
                    "adopt",
                    request
                    | {
                        "apply": True,
                        "authorize": True,
                        "expect_plan_digest": preview["data"]["plan_digest"],
                    },
                )
            ).structured_content
            assert applied["verdict"] == "pass"
            assert target.is_dir()
            status = (await client.call_tool("status")).structured_content
            assert status["data"]["root"] == str(target)
        with pytest.raises(ValueError, match="formation_target_exists"):
            create_server(target, create_target=True)

    asyncio.run(exercise())


def test_absent_target_mcp_rejects_retargeted_parent(tmp_path, monkeypatch):
    """A moved alias cannot redirect a root-bound formation transport."""
    original, foreign = tmp_path / "original", tmp_path / "foreign"
    original.mkdir()
    foreign.mkdir()
    alias = tmp_path / "alias"
    alias.symlink_to(original, target_is_directory=True)
    monkeypatch.setenv("ETHOS_ACTOR", "agent:test:case:formation")
    server = create_server(alias / "new-project", create_target=True)
    alias.unlink()
    alias.symlink_to(foreign, target_is_directory=True)

    async def exercise():
        async with Client(server) as client:
            result = await client.call_tool(
                "adopt",
                {
                    "create": True,
                    "starter": "foundation",
                    "purpose": "Govern a new repository.",
                    "author_name": "Test Contributor",
                    "author_email": "test@example.invalid",
                    **fixture_signer_inputs(),
                },
                raise_on_error=False,
            )
            assert result.is_error
            assert not (original / "new-project").exists()
            assert not (foreign / "new-project").exists()

    asyncio.run(exercise())


@pytest.mark.parametrize("boundary", ["cancel", "deadline"])
def test_cancelled_call_drains_before_successor(tmp_path, boundary):
    started, release, finished = threading.Event(), threading.Event(), threading.Event()
    successor = threading.Event()
    server = create_server(tmp_path, timeout_seconds=0.02 if boundary == "deadline" else 30)

    @server.tool
    def blocked() -> dict[str, bool]:
        started.set()
        assert release.wait(5)
        finished.set()
        return {"finished": True}

    @server.tool
    def following() -> dict[str, bool]:
        successor.set()
        return {"previous_finished": finished.is_set()}

    async def exercise():
        async with Client(server) as client:
            first = asyncio.create_task(client.call_tool("blocked", raise_on_error=False))
            try:
                assert await asyncio.to_thread(started.wait, 3)
                if boundary == "cancel":
                    first.cancel()
                second = asyncio.create_task(client.call_tool("following", raise_on_error=False))
                await asyncio.sleep(0.05)
                assert not finished.is_set()
                assert not successor.is_set()
                release.set()
                with suppress(asyncio.CancelledError):
                    result = await first
                    assert result.is_error
                    assert "observe before retry" in str(result.content)
                result = await asyncio.wait_for(second, 3)
                if boundary == "deadline":
                    assert result.is_error
                    result = await client.call_tool("following")
                assert result.structured_content == {"previous_finished": True}
            finally:
                release.set()

    asyncio.run(exercise())
    assert finished.is_set()
