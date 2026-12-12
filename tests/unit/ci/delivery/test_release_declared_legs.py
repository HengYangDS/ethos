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


_EXPRESSION = re.compile(r"\$\{\{(.*?)\}\}")


def _workflow_jobs() -> dict:
    return yaml.safe_load((_ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8"))["jobs"]


def _assembler_arguments(run: str) -> tuple[list[str], dict[str, str]]:
    """Split a step's command after the script path, each `${{ … }}` one opaque word."""
    expressions: dict[str, str] = {}

    def opaque(match: re.Match[str]) -> str:
        word = f"@expression-{len(expressions)}@"
        expressions[word] = match.group(1).strip()
        return word

    words = shlex.split(_EXPRESSION.sub(opaque, run))
    return words[words.index("tools/ci/delivery/release_assets.py") + 1 :], expressions


@pytest.mark.parametrize("job", ["release-platforms", "rehearsal-platforms"])
def test_the_legs_run_each_declared_host_once(job):
    """No leg tolerates a failure, and the matrix runs every declared host once and no other."""
    legs = _workflow_jobs()[job]
    matrix = legs["strategy"]["matrix"]
    assert "continue-on-error" not in legs
    assert not [step for step in legs["steps"] if "continue-on-error" in step]
    included = sorted(leg["host"] for leg in matrix["include"])
    assert sorted(matrix["host"]) == included == sorted(HOSTS)


def test_every_step_that_runs_the_assembler_satisfies_its_command_line():
    """A step that drops or narrows an option of the assembler fails here.

    Each step parses with the assembler's own command line and names the declared version file,
    its job's head as a workflow expression and the declared hosts. The publication runs the tag's
    assembler with main's workflow; this test reads the two at one commit.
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
        arguments, expressions = _assembler_arguments(run)
        try:
            options = release_assets.parser().parse_args(arguments)
        except SystemExit:
            pytest.fail(f"{name}: the assembler refuses the step's arguments")
        assert options.version_file == version_file, name
        assert expressions.get(options.expect_head) == heads[name], name
        assert release_assets.declared_hosts(options.hosts) == HOSTS, name
