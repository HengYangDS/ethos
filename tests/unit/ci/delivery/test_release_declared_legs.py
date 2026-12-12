"""A release publishes every declared platform and refuses an undeclared one."""

import re
import shlex
from pathlib import Path

import pytest
import yaml

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from tests.support.release_legs import HOSTS
from tests.support.release_legs import assemble_release
from tools.ci.delivery import release_assets

_ROOT = Path(__file__).resolve().parents[4]


def test_an_artifact_of_an_undeclared_platform_refuses(tmp_path):
    """A stray or renamed leg cannot publish a platform that no release leg declares."""
    with pytest.raises(ValueError, match="release_assets_host_undeclared:macos-arm64"):
        assemble_release(tmp_path, hosts=HOSTS - {"macos-arm64"})
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("hosts", [frozenset(), HOSTS | {"solaris-x64"}], ids=["none", "unknown"])
def test_invalid_declarations_refuse(tmp_path, hosts):
    """The declared hosts are known host names, and at least one."""
    with pytest.raises(ValueError, match="release_assets_hosts_invalid"):
        assemble_release(tmp_path, hosts=hosts)


def test_the_command_line_takes_the_declared_hosts():
    """The hosts are one comma-separated list of known names, each named once."""
    hosts = release_assets.declared_hosts("linux-arm64,linux-x64,")
    assert hosts == frozenset({"linux-arm64", "linux-x64"})
    with pytest.raises(ValueError, match="release_assets_hosts_invalid"):
        release_assets.declared_hosts("linux-x64,linux-x64")


def _workflow_jobs() -> dict:
    return yaml.safe_load((_ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8"))["jobs"]


def test_the_release_legs_run_the_declared_hosts():
    """No leg tolerates a failure, and the matrix runs the declared hosts and no other."""
    platforms = _workflow_jobs()["release-platforms"]
    matrix = platforms["strategy"]["matrix"]
    assert "continue-on-error" not in platforms
    assert not [step for step in platforms["steps"] if "continue-on-error" in step]
    assert set(matrix["host"]) == {leg["host"] for leg in matrix["include"]} == HOSTS


def test_every_step_that_runs_the_assembler_satisfies_its_command_line():
    """A step that drops or narrows an option of the assembler fails here.

    Each step parses with the assembler's own command line and names the declared version file,
    its job's head and the declared hosts. The publication runs the tag's assembler with main's
    workflow; this test reads the two at one commit.
    """
    heads = {"release-publish": "inputs.release_head", "rehearsal-assets": "github.sha"}
    version_file = Path(load_repository_paradigm().release.version_file)
    runs = [
        (name, step["run"])
        for name, job in _workflow_jobs().items()
        for step in job.get("steps", ())
        if "release_assets.py" in step.get("run", "")
    ]
    assert sorted(name for name, _ in runs) == sorted(heads)
    for name, run in runs:
        assert "\n" not in run.strip(), name
        words = shlex.split(re.sub(r"\$\{\{\s*([^}]*?)\s*\}\}", r"\1", run))
        script = words.index("tools/ci/delivery/release_assets.py")
        options = release_assets.parser().parse_args(words[script + 1 :])
        assert (options.version_file, options.expect_head) == (version_file, heads[name]), name
        assert release_assets.declared_hosts(options.hosts) == HOSTS, name
