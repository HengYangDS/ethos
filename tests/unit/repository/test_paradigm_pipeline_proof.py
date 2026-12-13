"""Each Forge a governed repository runs CI on has a job that runs ETHOS's full proof."""

from typing import TYPE_CHECKING
from typing import cast

import pytest

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.policy.projections import COMMON_MODEL
from tests.support.paradigm import CONFORMING
from tests.support.paradigm import PROOF_STEP
from tests.support.paradigm import PROVING_WORKFLOW
from tests.support.paradigm import paradigm_report

if TYPE_CHECKING:
    from pathlib import Path

_GITLAB = ".gitlab-ci.yml"
_GITHUB = ".github/workflows/test.yml"
_JOB = f"verify:\n  script:\n    - {PROOF_STEP}\n"
_TEMPLATE = f".proof:\n  script:\n    - {PROOF_STEP}\n"


def _proof_gaps(root: Path, ci: dict[str, str]) -> list[dict[str, str]]:
    """Report a conforming tree whose only CI files are `ci`; a reporting gap blocks nothing."""
    files = {path: text for path, text in CONFORMING.items() if path != PROVING_WORKFLOW}
    report = paradigm_report(root, {**files, **ci})
    assert (report["verdict"], report["required_gaps"]) == ("pass", [])
    gaps = cast("list[dict[str, str]]", report["gaps"])
    return [gap for gap in gaps if gap["obligation"] == "pipeline-proof"]


def test_the_obligation_reports_and_refuses_nothing() -> None:
    """A release that first ships the obligation names its gaps and blocks no verdict."""
    assert not load_repository_paradigm().armed("pipeline-proof")


@pytest.mark.parametrize(
    ("ci", "carriers"),
    [
        ({PROVING_WORKFLOW: CONFORMING[PROVING_WORKFLOW], _GITLAB: _JOB}, []),
        ({_GITHUB: "jobs:\n  t:\n    steps:\n      - run: pytest\n"}, [".github/workflows/"]),
        ({_GITLAB: _JOB.replace("--json", "--gate lint --json")}, [_GITLAB]),
        ({_GITLAB: _JOB.replace("--execute ", "")}, [_GITLAB]),
        ({_GITLAB: f"{_TEMPLATE}verify:\n  extends: .proof\n"}, []),
        ({_GITLAB: _TEMPLATE}, [_GITLAB]),
        ({_GITLAB: f"default:\n  script:\n    - {PROOF_STEP}\n"}, [_GITLAB]),
        (
            {_GITLAB: f"verify:\n  before_script:\n    - {PROOF_STEP}\n  script: [pytest]\n"},
            [_GITLAB],
        ),
        (
            {_GITLAB: f"{_TEMPLATE}.test:\n  script: [pytest]\nv:\n  extends: [.proof, .test]\n"},
            [_GITLAB],
        ),
        ({_GITLAB: "verify:\n  script: python -I -m ethos.cli prove --execute --full\n"}, []),
        (
            {
                _GITHUB: "jobs:\n  v:\n    steps:\n      - run: |\n          ethos prove \\\n"
                "            --execute --full\n"
            },
            [],
        ),
    ],
    ids=[
        "both-forges",
        "github-without",
        "focused",
        "unexecuted",
        "extends",
        "template-alone",
        "default",
        "before-script",
        "last-template-wins",
        "module",
        "continued-line",
    ],
)
def test_a_forge_holds_the_rule_with_a_job_of_the_full_proof(
    tmp_path: Path, ci: dict[str, str], carriers: list[str]
) -> None:
    """A job's own or inherited step that runs the full proof holds its Forge; nothing else does."""
    assert [gap["carrier"] for gap in _proof_gaps(tmp_path, ci)] == carriers


def test_the_repair_names_the_common_model(tmp_path: Path) -> None:
    """With no pipeline file the repository is asked for CI, generated from the common model."""
    gaps = _proof_gaps(tmp_path, {})
    assert [gap["carrier"] for gap in gaps] == [".config/ci/"]
    assert gaps[0]["repair"].startswith("run CI on at least one Forge")
    assert f"as {COMMON_MODEL} generates it through `ethos lane project`" in gaps[0]["repair"]
