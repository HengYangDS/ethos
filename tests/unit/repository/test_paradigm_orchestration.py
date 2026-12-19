"""Repository orchestration runs through native commands and toolchain-owner tasks."""

import hashlib
import json
from typing import TYPE_CHECKING

import pytest
import yaml

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.orchestration import CiStep
from ethos.repository.paradigm.orchestration import ci_steps
from ethos.repository.paradigm.orchestration import forge_only_sessions
from ethos.repository.paradigm.orchestration import inline_shell
from ethos.repository.paradigm.orchestration import orchestration_gaps
from ethos.repository.paradigm.orchestration import runner_sessions
from tests.support.governed_repository import write_tree

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    "command",
    [
        "uv run --frozen python -m nox -s lint",
        "uv run nox -s tests -- --first \\\n  --second\n",
        'test "$QUALITY_RESULT" = success',
        "mise run check",
        "git checkout ${{ github.event.pull_request.head.sha || github.sha }}",
        "python -c 'import sys; sys.exit(0 if True else 1)'",
        "ethos prove --json > build/report.json 2>&1",
        "FOO=1 mise run check",
        "mise run check  # one task; no chaining && here",
        "find . -name '*.orig' -exec rm {} \\;",
        "echo ${R:-a;b} ${S:-c|d&e} ${#T}",
        "echo \\$${X:-a;b}",
        "\nuv sync --locked\n",
    ],
)
def test_one_native_command_with_arguments_is_not_inline_shell(command: str) -> None:
    """Continued arguments, redirection, quoted text and Forge expressions are one command."""
    assert not inline_shell(command)


@pytest.mark.parametrize(
    "command",
    [
        "cd tools && make",
        "uv sync; npm ci",
        "npm ci || true",
        "git ls-files | wc -l",
        "if test -f x; then make; fi",
        "for name in a b; do echo $name; done",
        "while true\ndo sleep 1\ndone",
        "case $OS in linux) make ;; esac",
        "ethos prove --expect-head $(git rev-parse HEAD)",
        'echo "$(date)"',
        "echo `date`",
        "uv sync --locked\nnpm ci",
        "server & client",
        "echo ${R:-a}; ls",
        "echo ${R:-$(date)}",
        "echo ${ date; }",
        "x=${line%% #*}\necho $x",
        "echo $${x; echo second",
        "echo ${A:-${ echo one; echo two; }}",
    ],
)
def test_a_shell_program_in_one_step_is_inline_shell(command: str) -> None:
    """Chains, pipes, control flow, substitution, background jobs and several lines are programs."""
    assert inline_shell(command)


def test_ci_steps_read_every_gitlab_script_and_github_run() -> None:
    """Each script entry and run step is one step with its job and a carrier naming its position."""
    gitlab = (
        "default:\n  before_script: [mise run bootstrap]\n"
        ".shared: &shared\n  - mise run check\n"
        "verify:\n  script:\n    - !reference [.shared]\n    - mise run fix\n"
        "  after_script: [echo done]\n"
        "variables:\n  FOO: bar\n"
    )
    assert ci_steps("gitlab", ".gitlab-ci.yml", gitlab) == [
        CiStep(".gitlab-ci.yml:default.before_script[0]", "default", "mise run bootstrap"),
        CiStep(".gitlab-ci.yml:verify.script[1]", "verify", "mise run fix"),
        CiStep(".gitlab-ci.yml:verify.after_script[0]", "verify", "echo done"),
    ]
    github = (
        "on: push\njobs:\n  quality:\n    steps:\n      - uses: actions/checkout@v5\n"
        "      - run: mise run check\n      - name: Fix\n        run: mise run fix\n"
    )
    assert ci_steps("github", ".github/workflows/ci.yml", github) == [
        CiStep(".github/workflows/ci.yml:jobs.quality.steps[1]", "quality", "mise run check"),
        CiStep(".github/workflows/ci.yml:jobs.quality.steps[2]", "quality", "mise run fix"),
    ]
    assert ci_steps("gitlab", ".gitlab-ci.yml", "verify: [\n") == []
    assert ci_steps("forgejo", ".forgejo/workflows/ci.yml", github) == []


def _gaps(root: Path, files: dict[str, str]) -> list[tuple[str, str]]:
    write_tree(root, files)
    gaps = orchestration_gaps(load_repository_paradigm(), root, frozenset(files))
    return [(gap.required_gap, gap.repair) for gap in gaps]


_PROFILE = 'profile_id = "sample"\n\n[proof]\ngate_registry = "system/gates.toml"\n'
_REGISTRY = (
    'schema_version = 1\nid = "sample"\n\n'
    '[proof_sets]\ndefault = ["secrets"]\nfull = ["secrets"]\n\n'
    '[[gates]]\nid = "secrets"\nkind = "security"\ncommand = {command}\n'
)


def test_a_gate_or_step_running_a_repository_script_is_shell_orchestration(tmp_path: Path) -> None:
    """The scenario's gate and CI step both name the script and their native repair."""
    script = "tools/ci/run-secrets-scan.sh"
    files = {
        script: "#!/bin/sh\ngitleaks dir .\n",
        ".ethos/profile.toml": _PROFILE,
        "system/gates.toml": _REGISTRY.format(command=f'["{script}"]'),
        ".gitlab-ci.yml": f"secrets:\n  script: [{script}]\n",
    }
    repair = f"replace {script} with a native command or toolchain-owner task"
    assert _gaps(tmp_path, files) == [
        ("repository_paradigm_shell_orchestration:.gitlab-ci.yml:secrets.script[0]", repair),
        ("repository_paradigm_shell_orchestration:system/gates.toml:gates.secrets", repair),
    ]


def test_a_ci_step_with_a_shell_program_is_inline_shell(tmp_path: Path) -> None:
    """The scenario's conditional names the step and the task that replaces it."""
    files = {
        ".github/workflows/ci.yml": (
            "on: push\njobs:\n  quality:\n    steps:\n"
            "      - run: if test -f x; then mise run check; fi\n"
        )
    }
    assert _gaps(tmp_path, files) == [
        (
            "repository_paradigm_inline_shell:.github/workflows/ci.yml:jobs.quality.steps[0]",
            (
                "make the step invoke one native command or toolchain-owner task; move a sequence "
                "into a task, environment into the Forge's variables and a directory change into "
                "its working-directory key; record only an official installer or necessary "
                "operating-system glue in .config/ci/retained-steps.toml"
            ),
        )
    ]


def test_a_gate_that_runs_a_shell_program_is_inline_shell(tmp_path: Path) -> None:
    """A gate that hands a program to a shell interpreter embeds orchestration too."""
    files = {
        ".ethos/profile.toml": _PROFILE,
        "system/gates.toml": _REGISTRY.format(command='["bash", "-c", "gitleaks dir ."]'),
    }
    [(gap, _repair)] = _gaps(tmp_path, files)
    assert gap == "repository_paradigm_inline_shell:system/gates.toml:gates.secrets"


def test_a_profile_gate_that_runs_a_shell_program_is_inline_shell(tmp_path: Path) -> None:
    """Gates declared in the profile itself are judged like registry gates."""
    gates = "".join(
        f'[[proof.gates]]\nid = "{name}"\nkind = "{kind}"\ncommand = {command}\n'
        f'dimensions = {dimensions}\nexecution_mode = "subprocess"\nevidence_class = "{evidence}"\n'
        'trust_bearing = true\ntool_adapter = "repository-native"\n\n'
        for name, kind, command, dimensions, evidence in (
            (
                "sample-tests",
                "test",
                '["bash", "-c", "pytest && ruff check ."]',
                '["test"]',
                "proof",
            ),
            ("sample-static", "typing", '["ty", "check"]', '["static-analysis"]', "contract"),
        )
    )
    profile = (
        'profile_id = "sample"\n\n[proof]\n'
        'code_correctness_gates = ["sample-tests", "sample-static"]\n\n'
        '[proof.code_correctness_map]\nbehavior = "sample-tests"\n'
        f'static-analysis = "sample-static"\n\n{gates}'
    )
    [(gap, _repair)] = _gaps(tmp_path, {".ethos/profile.toml": profile})
    assert gap == "repository_paradigm_inline_shell:.ethos/profile.toml:proof.gates.sample-tests"


@pytest.mark.parametrize("registry", [None, "schema_version = [\n"])
def test_an_absent_or_unreadable_gate_registry_is_left_to_its_owner(
    tmp_path: Path, registry: str | None
) -> None:
    """Only a readable gate registry contributes gate commands; its owner reports the rest."""
    files = {".ethos/profile.toml": _PROFILE}
    if registry is not None:
        files["system/gates.toml"] = registry
    assert _gaps(tmp_path, files) == []


def test_native_gates_and_steps_conform(tmp_path: Path) -> None:
    """Native commands and owner tasks, in gates and in both Forges, need no repair."""
    files = {
        ".ethos/profile.toml": _PROFILE,
        "system/gates.toml": _REGISTRY.format(command='["mise", "run", "secrets"]'),
        ".gitlab-ci.yml": "secrets:\n  script: [mise run secrets]\n",
        ".github/workflows/ci.yml": (
            "on: push\njobs:\n  a:\n    steps:\n      - run: mise run check\n"
        ),
    }
    assert _gaps(tmp_path, files) == []


_RECORD = ".config/ci/retained-steps.toml"
_GLUE = 'cd "$CI_PROJECT_DIR"\nulimit -n 4096\n'
_GLUE_STEP = (
    f"linux:\n  script:\n    - |\n      {_GLUE.replace(chr(10), chr(10) + '      ').rstrip()}\n"
)


def _record(command: str, **fields: object) -> str:
    """Return one `[[step]]` entry that retains a command, with fields overridden or dropped."""
    entry: dict[str, object] = {
        "file": ".gitlab-ci.yml",
        "jobs": ["linux"],
        "sha256": hashlib.sha256(command.encode("utf-8")).hexdigest(),
        "class": "operating-system-glue",
        "owner": "CI pipeline model",
        "reason": "The runner needs a higher descriptor limit before the commands that follow.",
        "platforms": ["linux"],
        "evidence": "GitLab job 55210 ran it on ci-linux-arm64-container",
    }
    entry.update(fields)
    lines = [f"{key} = {json.dumps(value)}" for key, value in entry.items() if value is not None]
    return "[[step]]\n" + "\n".join(lines) + "\n"


def _identities(root: Path, files: dict[str, str]) -> list[str]:
    return sorted(gap for gap, _repair in _gaps(root, files))


def test_recorded_glue_in_a_ci_step_conforms(tmp_path: Path) -> None:
    """The scenario's complete record names the step's file, job and exact text digest."""
    files = {".gitlab-ci.yml": _GLUE_STEP, _RECORD: _record(_GLUE)}
    assert _gaps(tmp_path, files) == []


def test_recorded_glue_survives_another_yaml_quoting(tmp_path: Path) -> None:
    """The digest covers the parsed step text, so a quoted scalar keeps the record current."""
    quoted = f"linux:\n  script:\n    - {json.dumps(_GLUE)}\n"
    files = {".gitlab-ci.yml": quoted, _RECORD: _record(_GLUE)}
    assert _gaps(tmp_path, files) == []


def test_edited_glue_reports_the_step_and_the_stale_record(tmp_path: Path) -> None:
    """Changing what runs re-reports the inline shell and leaves the record matching nothing."""
    edited = _GLUE_STEP.replace("4096", "8192")
    files = {".gitlab-ci.yml": edited, _RECORD: _record(_GLUE)}
    assert _gaps(tmp_path, files) == [
        (
            "repository_paradigm_inline_shell:.gitlab-ci.yml:linux.script[0]",
            (
                "make the step invoke one native command or toolchain-owner task; move a sequence "
                "into a task, environment into the Forge's variables and a directory change into "
                "its working-directory key; record only an official installer or necessary "
                "operating-system glue in .config/ci/retained-steps.toml"
            ),
        ),
        (
            "repository_paradigm_retained_step:.config/ci/retained-steps.toml:step[0].linux",
            (
                "re-record the edited step after re-justifying it, or remove linux from this "
                "record when the job no longer needs a retained shell program"
            ),
        ),
    ]


def test_each_listed_job_must_carry_the_recorded_step(tmp_path: Path) -> None:
    """A matching sibling cannot keep a deleted copy alive, and an unlisted copy is not admitted."""
    body = _GLUE_STEP.split("\n", 1)[1]
    pipeline = f"linux:\n{body}linux-review:\n{body}linux-release:\n  script: [mise run release]\n"
    files = {
        ".gitlab-ci.yml": pipeline,
        _RECORD: _record(_GLUE, jobs=["linux", "linux-release"]),
    }
    assert _identities(tmp_path, files) == [
        "repository_paradigm_inline_shell:.gitlab-ci.yml:linux-review.script[0]",
        "repository_paradigm_retained_step:.config/ci/retained-steps.toml:step[0].linux-release",
    ]


def test_github_glue_is_retained_by_its_job(tmp_path: Path) -> None:
    """A GitHub run step is named by its workflow file and job like a GitLab entry."""
    workflow = "on: push\njobs:\n  native:\n    steps:\n      - run: " + json.dumps(_GLUE) + "\n"
    files = {
        ".github/workflows/verify.yml": workflow,
        _RECORD: _record(_GLUE, file=".github/workflows/verify.yml", jobs=["native"]),
    }
    assert _gaps(tmp_path, files) == []


@pytest.mark.parametrize(
    "fields",
    [
        {"evidence": None},
        {"evidence": " "},
        {"owner": ""},
        {"class": "convenience"},
        {"platforms": ["beos"]},
        {"platforms": []},
        {"jobs": []},
        {"jobs": ["linux", "linux"]},
        {"sha256": "ABC"},
        {"waiver": "always"},
    ],
    ids=[
        "no-evidence",
        "blank-evidence",
        "blank-owner",
        "uncatalogued-class",
        "uncatalogued-platform",
        "no-platforms",
        "no-jobs",
        "duplicate-job",
        "malformed-digest",
        "unknown-key",
    ],
)
def test_an_incomplete_record_admits_nothing(tmp_path: Path, fields: dict[str, object]) -> None:
    """The scenario's record without evidence or with an uncatalogued value is reported itself."""
    files = {".gitlab-ci.yml": _GLUE_STEP, _RECORD: _record(_GLUE, **fields)}
    gaps = dict(_gaps(tmp_path, files))
    assert sorted(gaps) == [
        "repository_paradigm_inline_shell:.gitlab-ci.yml:linux.script[0]",
        "repository_paradigm_retained_step:.config/ci/retained-steps.toml:step[0]",
    ]
    assert gaps["repository_paradigm_retained_step:.config/ci/retained-steps.toml:step[0]"] == (
        "give each [[step]] exactly file, jobs, sha256, class, owner, reason, platforms and "
        "evidence: distinct jobs and platforms, a class from official-installer, "
        "operating-system-glue, platforms from darwin, linux, and the lowercase "
        "SHA-256 of the step text"
    )


@pytest.mark.parametrize("platforms", [["linux", "windows"], ["windows"]], ids=["mixed", "alone"])
def test_a_record_naming_a_leaving_platform_is_read_and_reported(
    tmp_path: Path, platforms: list[str]
) -> None:
    """A platform that left the catalogue keeps its record's step retained for one release."""
    files = {
        ".gitlab-ci.yml": _GLUE_STEP,
        _RECORD: _record(_GLUE, platforms=platforms),
    }
    gaps = dict(_gaps(tmp_path, files))
    assert gaps == {
        "repository_paradigm_retained_step_platform:.config/ci/retained-steps.toml:step[0]": (
            "remove the platform windows from the entry, and the entry with its step when no "
            "other platform runs it"
        )
    }
    assert not load_repository_paradigm().armed("retained-step-platform")


@pytest.mark.parametrize("record", ["[[step]\n", "step = 1\n", "[[step]]\n[step.file]\n"])
def test_an_unreadable_record_is_reported(tmp_path: Path, record: str) -> None:
    """A record that is not TOML with `[[step]]` tables admits no step and is reported."""
    files = {".gitlab-ci.yml": _GLUE_STEP, _RECORD: record}
    assert (
        _identities(tmp_path, files)[0]
        == "repository_paradigm_inline_shell:.gitlab-ci.yml:linux.script[0]"
    )
    assert any(
        gap.startswith(f"repository_paradigm_retained_step:{_RECORD}")
        for gap in _identities(tmp_path, files)
    )


def test_a_gate_cannot_be_retained(tmp_path: Path) -> None:
    """The scenario's gate keeps its inline shell gap, and a record naming it matches nothing."""
    command = '["bash", "-c", "gitleaks dir ."]'
    files = {
        ".ethos/profile.toml": _PROFILE,
        "system/gates.toml": _REGISTRY.format(command=command),
        _RECORD: _record("gitleaks dir .", file="system/gates.toml", jobs=["secrets"]),
    }
    assert _identities(tmp_path, files) == [
        "repository_paradigm_inline_shell:system/gates.toml:gates.secrets",
        "repository_paradigm_retained_step:.config/ci/retained-steps.toml:step[0].secrets",
    ]


def test_a_step_running_a_tracked_script_is_not_retained(tmp_path: Path) -> None:
    """Retention admits inline shell only; a tracked script keeps its own admission path."""
    script = "tools/ci/run.sh"
    files = {
        script: "#!/bin/sh\nmise run check\n",
        ".gitlab-ci.yml": f"linux:\n  script: [{script}]\n",
        _RECORD: _record(script),
    }
    assert _identities(tmp_path, files) == [
        "repository_paradigm_retained_step:.config/ci/retained-steps.toml:step[0].linux",
        "repository_paradigm_shell_orchestration:.gitlab-ci.yml:linux.script[0]",
    ]


_SESSION_FILES = {
    ".github/workflows/ci.yml": (
        "jobs:\n  quality:\n    steps:\n"
        "      - run: uv run python -m nox -s lint\n"
        "      - run: uv run python -m nox -s hosted_verification\n"
        "  legs:\n    steps:\n"
        "      - run: uv run nox --sessions suite_leg journey -- 600\n"
        "      - run: |\n          nox -s scan \\\n            -- --tag v1\n"
        "          nox -s lint && nox -s after\n"
    ),
    ".gitlab-ci.yml": "verify:\n  script:\n    - python -m nox -s hosted_verification\n"
    "    - mise run check -s unrelated\n",
}


def test_a_session_that_only_a_forge_job_asks_for_is_listed_with_its_jobs(tmp_path: Path) -> None:
    """The pipeline files say which runner sessions no planned gate runs; no second list does."""
    write_tree(tmp_path, _SESSION_FILES)
    planned = ["/venv/bin/python -m nox -s lint", "ethos prove --full"]
    read = forge_only_sessions(
        load_repository_paradigm(), tmp_path, frozenset(_SESSION_FILES), planned
    )
    legs, quality = (f".github/workflows/ci.yml:{job}" for job in ("legs", "quality"))
    assert read == (
        3,
        {
            "after": [legs],
            "hosted_verification": [quality, ".gitlab-ci.yml:verify"],
            "journey": [legs],
            "scan": [legs],
            "suite_leg": [legs],
        },
    )


@pytest.mark.parametrize(
    ("command", "sessions"),
    [
        ("nox -e lint", {"lint"}),
        ("nox --session=lint", {"lint"}),
        ("nox -s lint tests -- -x", {"lint", "tests"}),
        ("nox -s tests-${{ matrix.python }}", set()),
        ("pip install nox && pytest -s tests/unit", set()),
        ("nox\n-s lint", set()),
        ("nox -s lint  # run the lint session", {"lint"}),
        ("nox -s lint > out.log", {"lint"}),
        ("(cd docs && nox -s lint)", {"lint"}),
    ],
)
def test_a_session_is_a_whole_name_after_the_runner_s_own_flag(
    command: str, sessions: set[str]
) -> None:
    """No part of an expression, comment or redirection, and no other command's flag, is one."""
    assert runner_sessions(command) == sessions


@pytest.mark.parametrize(
    ("command", "sessions"),
    [
        ("nox -s tests-${{ matrix.python }} lint", set()),
        ('nox -s "lint"', set()),
        ("nox --python ${{ matrix.python || '3.12' }} -s tests", set()),
        ("nox -t ci -- -s lint", {"lint"}),
        ("nox -s tests/unit", {"tests"}),
        ("pip install nox -e pkgdir", {"pkgdir"}),
    ],
)
def test_the_reader_s_stated_misreadings_are_the_ones_it_has(
    command: str, sessions: set[str]
) -> None:
    """Three forms miss a session and three list one that no job runs; the reference says so."""
    assert runner_sessions(command) == sessions


def test_jobs_of_one_name_in_two_workflows_are_two_jobs(tmp_path: Path) -> None:
    """A job is named by its pipeline file, so two workflows keep their own `build`."""
    step = "jobs:\n  build:\n    steps:\n      - run: nox -s {}\n"
    files = {f".github/workflows/{name}.yml": step.format(name) for name in ("ci", "release")}
    write_tree(tmp_path, files)

    read = forge_only_sessions(load_repository_paradigm(), tmp_path, frozenset(files), [])

    assert read == (
        2,
        {name: [f".github/workflows/{name}.yml:build"] for name in ("ci", "release")},
    )


def test_a_place_that_jobs_inherit_from_counts_as_a_job_of_its_own_name(
    tmp_path: Path,
) -> None:
    """GitLab's `default` and a hidden template are read as jobs: no inheritance is resolved."""
    files = {
        ".gitlab-ci.yml": "default:\n  before_script: [nox -s bootstrap]\n"
        ".template:\n  script: [nox -s shared]\n"
        "verify:\n  script: [nox -s lint]\n",
        ".github/workflows/ci.yml": "jobs:\n  default:\n    steps:\n      - run: nox -s lint\n",
    }
    write_tree(tmp_path, files)

    read = forge_only_sessions(load_repository_paradigm(), tmp_path, frozenset(files), [])

    assert read == (
        4,
        {
            "bootstrap": [".gitlab-ci.yml:default"],
            "lint": [".github/workflows/ci.yml:default", ".gitlab-ci.yml:verify"],
            "shared": [".gitlab-ci.yml:.template"],
        },
    )


def test_forge_sessions_are_none_without_a_pipeline_and_refuse_an_unreadable_one(
    tmp_path: Path,
) -> None:
    """No pipeline file reads as no job; a tracked pipeline file that is gone is never empty."""
    paradigm = load_repository_paradigm()
    assert forge_only_sessions(paradigm, tmp_path, frozenset({"README.md"}), []) == (0, {})
    with pytest.raises(ValueError, match=r"\.gitlab-ci\.yml"):
        forge_only_sessions(paradigm, tmp_path, frozenset({".gitlab-ci.yml"}), [])
    (tmp_path / ".gitlab-ci.yml").write_text("verify: [unclosed\n", encoding="utf-8")
    with pytest.raises(ValueError, match=r"\.gitlab-ci\.yml cannot be parsed at line \d+") as torn:
        forge_only_sessions(paradigm, tmp_path, frozenset({".gitlab-ci.yml"}), [])
    assert isinstance(torn.value.__cause__, yaml.YAMLError)
    (tmp_path / ".gitlab-ci.yml").write_text("- verify\n", encoding="utf-8")
    with pytest.raises(ValueError, match=r"cannot be read as a gitlab pipeline"):
        forge_only_sessions(paradigm, tmp_path, frozenset({".gitlab-ci.yml"}), [])
    with pytest.raises(ValueError, match=r"cannot be read as a forgejo pipeline"):
        ci_steps("forgejo", ".forgejo/workflows/ci.yml", "jobs: {}\n", strict=True)
