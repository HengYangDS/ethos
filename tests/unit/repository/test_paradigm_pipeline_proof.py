"""Each Forge a governed repository runs CI on has a job that runs ETHOS's full proof."""

from typing import TYPE_CHECKING
from typing import cast

import pytest

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.repair import paradigm_repair_plan
from ethos.repository.paradigm.repair import repair_next_action
from ethos.repository.policy.projections import COMMON_MODEL
from tests.support.paradigm import CONFORMING
from tests.support.paradigm import PROOF_JOBS
from tests.support.paradigm import PROOF_STEP
from tests.support.paradigm import PROVING_WORKFLOW
from tests.support.paradigm import paradigm_report

if TYPE_CHECKING:
    from pathlib import Path

_GITLAB = ".gitlab-ci.yml"
_WORKFLOWS = ".github/workflows/"
_GITHUB = f"{_WORKFLOWS}test.yml"
_JOB = PROOF_JOBS["gitlab"]
_TEMPLATE = f".proof:\n  script:\n    - {PROOF_STEP}\n"
_EXTENDS = "verify:\n  extends: [.proof"
_RUN = "jobs:\n  v:\n    steps:\n      - run: "
_BLOCK = f"{_RUN}|\n          "
_ESCAPED_BLANK = PROOF_STEP.replace("report.json", "report\\ #x --gate lint")
_CONTINUED = PROOF_STEP.replace("report.json", "r\\\n          #y --gate lint")
_JOINED = PROOF_STEP.replace("--execute ", "--execute\\\n          ")
_SUBSTITUTED = PROOF_STEP.replace("report.json", "$\\\n          (id)")
_EXPANDED = PROOF_STEP.replace("report.json", "${R:- #} --gate lint")
_COMMENT_CONTINUED = f"{PROOF_STEP}  # note \\\n          --gate lint"
_TWO_EXPRESSIONS = PROOF_STEP.replace(
    "> report.json", "> ${{ runner.temp }}/a --gate lint 2> ${{ runner.temp }}/b"
)
_UNPROVEN = f"{_RUN}pytest\n"
_EXPRESSION_TARGET = _RUN + "ethos prove --full > ${{ vars.REPORT }} --execute\n"
_EXPRESSION_JOINED = _RUN + "ethos prove --execute >${{ vars.REPORT }} --full\n"


def _report(root: Path, ci: dict[str, str]) -> dict[str, object]:
    """Report a conforming tree whose only CI files are `ci`."""
    files = {path: text for path, text in CONFORMING.items() if path != PROVING_WORKFLOW}
    return paradigm_report(root, {**files, **ci})


def _proof_gaps(root: Path, ci: dict[str, str]) -> list[dict[str, str]]:
    """Return the `pipeline-proof` gaps of `_report`; a reporting gap blocks nothing."""
    report = _report(root, ci)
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
        ({_GITHUB: _UNPROVEN}, [_WORKFLOWS]),
        (
            {PROVING_WORKFLOW: PROOF_JOBS["github"], _GITLAB: "verify:\n  script: [pytest]\n"},
            [_GITLAB],
        ),
        ({_GITHUB: _UNPROVEN, _GITLAB: _JOB}, [_WORKFLOWS]),
        ({_GITHUB: _EXPRESSION_TARGET}, [_WORKFLOWS]),
        ({_GITHUB: _EXPRESSION_JOINED}, [_WORKFLOWS]),
        ({PROVING_WORKFLOW: PROOF_JOBS["github"], ".github/workflows/weekly.yml": _UNPROVEN}, []),
        ({_GITLAB: _JOB.replace("--json", "--gate lint --json")}, [_GITLAB]),
        ({_GITLAB: _JOB.replace("--json", "--gate=lint --json")}, [_GITLAB]),
        ({_GITLAB: _JOB.replace("--json", "--scope docs --json")}, [_GITLAB]),
        ({_GITLAB: _JOB.replace("--full", "--full=false")}, [_GITLAB]),
        ({_GITLAB: _JOB.replace("--json", "--json --help")}, [_GITLAB]),
        ({_GITLAB: _JOB.replace("report.json", "report.json --gate lint")}, [_GITLAB]),
        ({_GITHUB: f"{_BLOCK}{PROOF_STEP}  # ETHOS's full proof\n"}, []),
        ({_GITLAB: _JOB.replace("report.json", "report#1.json --gate lint")}, [_GITLAB]),
        ({_GITLAB: _JOB.replace("report.json", "report\\#x --gate lint")}, [_GITLAB]),
        ({_GITLAB: _JOB.replace("report.json", "report\\\\#x --gate lint")}, [_GITLAB]),
        ({_GITHUB: f"{_BLOCK}{_ESCAPED_BLANK}\n"}, [_WORKFLOWS]),
        ({_GITLAB: _JOB.replace("report.json", "r\u00a0#x --gate lint")}, [_GITLAB]),
        ({_GITHUB: f"{_BLOCK}{_CONTINUED}\n"}, [_WORKFLOWS]),
        ({_GITLAB: "verify:\n  script: ethos prove --execute --full >#x\n"}, [_GITLAB]),
        ({_GITHUB: f"{_BLOCK}{_JOINED}\n"}, [_WORKFLOWS]),
        ({_GITHUB: f"{_BLOCK}{_SUBSTITUTED}\n"}, [_WORKFLOWS]),
        ({_GITHUB: f"{_BLOCK}{_EXPANDED}\n"}, [_WORKFLOWS]),
        ({_GITLAB: _JOB.replace("> report.json", "\\>&true")}, [_GITLAB]),
        ({_GITLAB: _JOB.replace("> report.json", "> >(cat)")}, [_GITLAB]),
        ({_GITLAB: _JOB.replace("> report.json", '> "report.json"')}, [_GITLAB]),
        ({_GITLAB: _JOB.replace("--execute --full", "--execute\u00a0--full")}, [_GITLAB]),
        ({_GITHUB: f"{_BLOCK}{_COMMENT_CONTINUED}\n"}, [_WORKFLOWS]),
        ({_GITLAB: _JOB.replace("> report.json", "> '#report.json' --gate lint")}, [_GITLAB]),
        ({_GITHUB: f"{_RUN}{PROOF_STEP.replace('> ', '> ${{ runner.temp }}/')}\n"}, []),
        (
            {_GITHUB: f"{_RUN}{PROOF_STEP.replace('--json', '--json ${{ inputs.more }}')}\n"},
            [_WORKFLOWS],
        ),
        ({_GITLAB: _JOB.replace("> report.json", ">& report.json")}, []),
        ({_GITLAB: "verify:\n  script: ethos prove --execute >report.json --full 2>&1\n"}, []),
        ({_GITLAB: "verify:\n  script: ethos prove --execute <<< x <& 0 <> f --full >> r\n"}, []),
        ({_GITLAB: "verify:\n  script: ethos prove --execute --full &> report.json\n"}, [_GITLAB]),
        ({_GITLAB: "verify:\n  script: ethos prove --execute > report.json --full\n"}, []),
        ({_GITLAB: _JOB.replace("--execute ", "")}, [_GITLAB]),
        ({_GITLAB: f"{_TEMPLATE}verify:\n  extends: .proof\n"}, []),
        ({_GITLAB: ".a:\n  extends: .b\n.b:\n  extends: .a\nverify:\n  extends: .a\n"}, [_GITLAB]),
        ({_GITLAB: f"{_TEMPLATE}verify:\n  extends: .proof\n  script: [pytest]\n"}, [_GITLAB]),
        ({_GITLAB: f"{_TEMPLATE}{_EXTENDS}, .included]\n"}, [_GITLAB]),
        (
            {_GITLAB: f"{_TEMPLATE}.t:\n  script: !reference [.x, script]\n{_EXTENDS}, .t]\n"},
            [_GITLAB],
        ),
        ({_GITLAB: f"spec:\n  inputs:\n    stage:\n      default: test\n---\n{_JOB}"}, [_GITLAB]),
        ({_GITLAB: f"variables:\n  script: {PROOF_STEP}\n"}, [_GITLAB]),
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
            {_GITHUB: f"{_BLOCK}ethos prove \\\n            --execute --full\n"},
            [],
        ),
        ({_GITLAB: "verify:\n  script: ['> ethos prove --host --execute --full']\n"}, [_GITLAB]),
        (
            {_GITLAB: "verify:\n  script: ['> report.json ethos prove --host --execute --full']\n"},
            [],
        ),
        ({_GITLAB: "verify:\n  script: ethos prove --execute --full >\n"}, [_GITLAB]),
        ({_GITLAB: "verify:\n  script: ethos 2>&1 prove --host --execute --full --json\n"}, []),
        ({_GITLAB: "verify:\n  script: ethos prove --execute --full > > report.json\n"}, [_GITLAB]),
        ({_GITLAB: "verify:\n  script: ['> >out ethos prove --execute --full']\n"}, [_GITLAB]),
        ({_GITHUB: f"{_RUN}{_TWO_EXPRESSIONS}\n"}, [_WORKFLOWS]),
        (
            {_GITLAB: f"{_TEMPLATE}.a:\n  extends: .b\n.b:\n  extends: .a\n{_EXTENDS}, .a]\n"},
            [_GITLAB],
        ),
    ],
    ids=[
        "both-forges",
        "github-without",
        "github-proves-gitlab-not",
        "gitlab-proves-github-not",
        "expression-as-target",
        "expression-joined-to-redirection",
        "either-file",
        "focused",
        "focused-valued",
        "scoped",
        "full-false",
        "help",
        "focused-after-redirection",
        "commented",
        "hash-in-target",
        "escaped-hash",
        "escaped-backslash-hash",
        "escaped-blank-hash",
        "unicode-space-hash",
        "continued-hash",
        "untargeted-redirection",
        "joined-flags",
        "continued-substitution",
        "parameter-expansion",
        "escaped-redirection",
        "process-substitution",
        "quoted-target",
        "unicode-space-flags",
        "comment-continued",
        "hash-quoted-target",
        "expression-target",
        "expression-argument",
        "both-streams",
        "attached-targets",
        "operators",
        "both-streams-under-sh",
        "full-after-redirection",
        "unexecuted",
        "extends",
        "extends-cycle",
        "own-script-wins",
        "parent-elsewhere",
        "parent-unread",
        "header-unread",
        "global-key",
        "template-alone",
        "default",
        "before-script",
        "last-template-wins",
        "module",
        "continued-line",
        "invocation-target",
        "redirection-before-invocation",
        "trailing-redirection",
        "redirection-inside-invocation",
        "redirection-then-redirection",
        "redirection-to-redirection",
        "two-expressions",
        "cycle-after-parent",
    ],
)
def test_a_forge_holds_the_rule_with_a_job_of_the_full_proof(
    tmp_path: Path, ci: dict[str, str], carriers: list[str]
) -> None:
    """A job's own or inherited step that runs the full proof holds its Forge; nothing else does."""
    assert [gap["carrier"] for gap in _proof_gaps(tmp_path, ci)] == carriers


def test_a_chain_that_could_skip_the_proof_is_no_proof(tmp_path: Path) -> None:
    """`true ||` makes the step a shell program: the paradigm refuses it, and it proves nothing."""
    report = _report(tmp_path, {_GITLAB: _JOB.replace("mise exec", "true || mise exec")})
    assert report["verdict"] == "block"
    gaps = cast("list[dict[str, str]]", report["gaps"])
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


def test_a_gap_that_blocks_leads_the_repair(tmp_path: Path) -> None:
    """The repair names what a verdict waits on before the proof gap, which is only reported."""
    proof = ParadigmGap("pipeline-proof", _WORKFLOWS, "run ETHOS's full proof in a job")
    shell = ParadigmGap("inline-shell", _GITHUB, "move the program into a script")
    plan = paradigm_repair_plan(tmp_path, [proof, shell])
    assert plan.report_only == (shell, proof)
    assert repair_next_action(plan) == shell.repair
