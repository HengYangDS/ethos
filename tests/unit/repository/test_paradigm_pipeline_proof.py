"""Each Forge a governed repository runs CI on has a job that runs ETHOS's full proof."""

from typing import TYPE_CHECKING
from typing import cast

import pytest

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.policy.projections import COMMON_MODEL
from tests.support.paradigm import CONFORMING
from tests.support.paradigm import PROOF_JOBS
from tests.support.paradigm import PROOF_STEP
from tests.support.paradigm import PROVING_WORKFLOW
from tests.support.paradigm import paradigm_report

if TYPE_CHECKING:
    from pathlib import Path

_GITLAB = ".gitlab-ci.yml"
_GITHUB = ".github/workflows/test.yml"
_JOB = PROOF_JOBS["gitlab"]
_TEMPLATE = f".proof:\n  script:\n    - {PROOF_STEP}\n"
_EXTENDS = "verify:\n  extends: [.proof"
_UNPROVEN = "jobs:\n  t:\n    steps:\n      - run: pytest\n"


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
        ({_GITHUB: _UNPROVEN}, [".github/workflows/"]),
        ({PROVING_WORKFLOW: PROOF_JOBS["github"], ".github/workflows/weekly.yml": _UNPROVEN}, []),
        ({_GITLAB: _JOB.replace("--json", "--gate lint --json")}, [_GITLAB]),
        ({_GITLAB: _JOB.replace("--json", "--gate=lint --json")}, [_GITLAB]),
        ({_GITLAB: _JOB.replace("--json", "--scope docs --json")}, [_GITLAB]),
        ({_GITLAB: _JOB.replace("--full", "--full=false")}, [_GITLAB]),
        ({_GITLAB: _JOB.replace("--json", "--json --help")}, [_GITLAB]),
        ({_GITLAB: _JOB.replace("--json", "--json > proof.json  # the report")}, []),
        ({_GITLAB: _JOB.replace("--execute ", "")}, [_GITLAB]),
        ({_GITLAB: f"{_TEMPLATE}verify:\n  extends: .proof\n"}, []),
        ({_GITLAB: f"{_TEMPLATE}verify:\n  extends: .proof\n  script: [pytest]\n"}, [_GITLAB]),
        ({_GITLAB: f"{_TEMPLATE}{_EXTENDS}, .included]\n"}, [_GITLAB]),
        (
            {_GITLAB: f"{_TEMPLATE}.t:\n  script: !reference [.x, script]\n{_EXTENDS}, .t]\n"},
            [_GITLAB],
        ),
        ({_GITLAB: f"spec:\n  inputs:\n    stage:\n      default: test\n---\n{_JOB}"}, []),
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
        ({_GITLAB: "verify:\n  script: python -I -m ethos.cli  prove --execute --full\n"}, []),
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
        "either-file",
        "focused",
        "focused-valued",
        "scoped",
        "full-false",
        "help",
        "redirected",
        "unexecuted",
        "extends",
        "own-script-wins",
        "parent-elsewhere",
        "parent-unread",
        "header",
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


def test_a_chain_that_could_hide_the_result_is_no_proof(tmp_path: Path) -> None:
    """`|| true` makes the step a shell program: the paradigm refuses it, and it proves nothing."""
    files = {path: text for path, text in CONFORMING.items() if path != PROVING_WORKFLOW}
    ci = {_GITLAB: _JOB.replace("--json", "--json || true")}
    gaps = cast("list[dict[str, str]]", paradigm_report(tmp_path, {**files, **ci})["gaps"])
    assert sorted((gap["obligation"], gap["carrier"]) for gap in gaps) == [
        ("inline-shell", f"{_GITLAB}:verify.script[0]"),
        ("pipeline-proof", _GITLAB),
    ]


@pytest.mark.parametrize(
    ("ci", "carrier", "asked"),
    [
        ({}, ".config/ci/", "run CI on at least one Forge"),
        ({_GITHUB: _UNPROVEN}, ".github/workflows/", "run ETHOS's full proof in a job of this"),
    ],
    ids=["no-ci", "forge"],
)
def test_the_repair_names_the_common_model(
    tmp_path: Path, ci: dict[str, str], carrier: str, asked: str
) -> None:
    """A repository is asked for CI, or a Forge for a job, generated from the common model."""
    gaps = _proof_gaps(tmp_path, ci)
    assert [gap["carrier"] for gap in gaps] == [carrier]
    assert gaps[0]["repair"].startswith(asked)
    assert f"as {COMMON_MODEL} generates it through `ethos lane project`" in gaps[0]["repair"]
