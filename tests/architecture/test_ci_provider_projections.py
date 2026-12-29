"""Hosted projections retain native policy and evidence transport boundaries."""

import json
import os
import re
import shlex
import sys
import tomllib
from pathlib import Path

import pytest
import yaml

import tools.ci.ci_projection as owner
import tools.ci.toolchain.native as native
from ethos.adapters.process import run_command
from ethos.adapters.projections.cue import compile_projections
from ethos.adapters.toolchain.mise import locked_tool
from ethos.repository.paradigm.parameters import seconds
from tests.support.registries import repository_registry_path
from tools.ci.ci_projection import check_templates
from tools.ci.ci_projection import compile_providers
from tools.ci.ci_projection import projection_entries

ROOT = Path(__file__).resolve().parents[2]
MISE_FLOOR = tomllib.loads((ROOT / ".config/mise/config.toml").read_text())["min_version"]


def _range_coordinates(command: str) -> tuple[str, ...]:
    arguments = shlex.split(command)
    assert arguments[:5] == ["uv", "run", "--frozen", "--offline", "--no-sync"]
    invocation = arguments[5 : arguments.index("--target-ref")]
    assert invocation == ["python", "-B", "-I", "-m", "ethos.cli", "hook", "commit-range"]
    probe = run_command(
        ROOT, (sys.executable, *invocation[1:], "--help"), timeout=seconds("tool"), env={"PATH": ""}
    )
    assert probe.returncode == 0
    assert arguments[-3:] == ["--root", ".", "--json"]
    options = arguments[arguments.index("--target-ref") : -3]
    assert options[::2] == ["--target-ref", "--proposed-head", "--remote-head", "--remote"]
    return tuple(options[1::2])


def test_dual_forge_projections_share_native_compilation(github, gitlab) -> None:
    assert "ETHOS_CI_PERSISTENT_TOOL_CACHE_DIR" not in gitlab["variables"]
    assert not set(gitlab["variables"]) & {"UV_OFFLINE", "NPM_CONFIG_OFFLINE"}
    assert {item["provider"] for item in projection_entries()} == {"github", "gitlab"}
    assert check_templates(json_output=False) == owner.check_workflow() == 0
    jobs = {"quality": github["jobs"]["quality"]}
    assert jobs["quality"]["runs-on"] == "ubuntu-24.04-arm"
    assert {
        github["jobs"][name]["steps"][0]["with"].get("ref")
        for name in ("quality", "host-conformance", "supply-image", "external-links")
    } == {"${{ github.event.pull_request.head.sha || github.sha }}"}
    steps = [step for job in jobs.values() for step in job["steps"]]
    assert all("self-hosted" not in str(job.get("runs-on", "")) for job in github["jobs"].values())
    assert not any(
        {"GIT_CONFIG_COUNT", "ETHOS_CI_PERSISTENT_TOOL_CACHE_DIR"}.intersection(step.get("env", {}))
        for step in steps
    )
    commands = [step.get("run", "") for step in steps]
    assert sum(" -m ethos.cli hook bind-trust --apply " in command for command in commands) == 1
    assert (
        commands.count("uv run --frozen --offline --no-sync python -m nox -s hosted_verification")
        == 1
    )
    assert github["jobs"]["external-links"]["continue-on-error"] is True
    assert "External links" not in [step.get("name") for step in jobs["quality"]["steps"]]
    assert "startsWith(github.ref, 'refs/heads/proposal/')" in github["jobs"]["supply-image"]["if"]
    supply = [step.get("run", "") for step in github["jobs"]["supply-image"]["steps"]]
    sha = "${{ github.sha }}"
    image = f"ghcr.io/hengyangds/ethos-ci-supply:{sha}"
    dockerfile = ".config/ci/supply/Dockerfile"
    # The build check reads every stage, so the smoke stage's named context must resolve too.
    assert [command for command in supply if command] == [
        (
            f"docker buildx build --check --platform linux/arm64 --file {dockerfile} "
            "--build-context workspace=. ."
        ),
        (
            f"docker buildx build --platform linux/arm64 --file {dockerfile} "
            "--target smoke --build-context workspace=. ."
        ),
        (
            f"docker buildx build --platform linux/arm64 --file {dockerfile} "
            f"--target supply --tag {image} --load ."
        ),
        f"docker push {image}",
        f"docker buildx imagetools inspect {image}",
    ]
    # Every step of the image job is listed: checkout, the three Docker builds, login, the two
    # Docker pushes. It runs Docker alone, so no tool in it reads an offline setting.
    assert [
        step.get("run") or step.get("uses") for step in github["jobs"]["supply-image"]["steps"]
    ] == [
        "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1",
        *[command for command in supply if command][:3],
        "docker/login-action@8aa5831fb8d48d8f76594c7ddde61ae58019f550",
        *[command for command in supply if command][3:],
    ]
    assert all(
        set(step) <= {"name", "run", "uses", "with"}
        for step in github["jobs"]["supply-image"]["steps"]
    )
    assert "env" not in github["jobs"]["supply-image"]
    assert all("env" not in step for step in github["jobs"]["supply-image"]["steps"])
    assert sum("actions/checkout@" in step.get("uses", "") for step in steps) == 1
    assert not any(
        " -m nox -s build" in command or " -m nox -s supply_chain" in command
        for command in commands
    )
    # Hosted workers come from pytest-xdist's own bound; GitHub keeps the carrier's `auto`.
    assert "PYTEST_XDIST_AUTO_NUM_WORKERS" not in github["jobs"]["quality"].get("env", {})
    assert gitlab["ethos:verify"]["variables"]["PYTEST_XDIST_AUTO_NUM_WORKERS"] == "4"
    upload = next(step for step in steps if step.get("name") == "Upload proof receipt")
    junit = "build/evidence/quality/tests/pytest/junit*.xml"
    assert junit in upload["with"]["path"]
    allure = "build/evidence/quality/tests/allure/"
    assert allure in upload["with"]["path"]
    assert upload["if"] == github["jobs"]["external-links"]["steps"][-1]["if"] == "always()"
    artifacts = gitlab["ethos:verify"]["artifacts"]
    assert artifacts["when"] == gitlab["ethos:external-links"]["artifacts"]["when"] == "always"
    assert "build/evidence/quality/tests/pytest/junit*.xml" in artifacts["paths"]
    # GitHub retains raw Allure results; GitLab's instance artifact limit cannot hold them.
    assert allure not in artifacts["paths"]
    assert artifacts["reports"]["junit"] == "build/evidence/quality/tests/pytest/junit*.xml"
    assert artifacts["reports"]["coverage_report"] == {
        "coverage_format": "cobertura",
        "path": "build/evidence/quality/tests/coverage/coverage.xml",
    }


@pytest.mark.parametrize("provider", ["github", "gitlab"])
def test_provider_commands_use_shared_owners_without_activating_mutation(provider, gitlab) -> None:
    entry = next(item for item in projection_entries() if item["provider"] == provider)
    text = (ROOT / entry["projection"]).read_text()
    assert "uv run --frozen --offline --no-sync python -m nox -s hosted_verification" in text
    assert re.findall(r"[\w./-]+\.sh\b", text) == []
    assert "ethos hook install" not in text
    assert "\n    - openspec validate" not in text
    if provider == "gitlab":
        jobs = {name.removeprefix("ethos:") for name in gitlab if name.startswith("ethos:")}
        jobs -= {"hosted-checks"}
        assert jobs == {"commit-policy", "external-links", "host-conformance", "npm", "verify"}
        assert gitlab["ethos:verify"]["script"][-1] == (
            "uv run --frozen --offline --no-sync python -m nox -s hosted_verification"
        )
        assert "external-links" not in " ".join(gitlab["ethos:verify"]["script"])
        assert gitlab["ethos:external-links"]["allow_failure"] is True
        bootstrap = gitlab["ethos:verify"]["before_script"]
        assert bootstrap[0] == 'sha256sum --check --quiet "$ETHOS_CI_SUPPLY_MANIFEST"'
        assert all(
            gitlab[name]["before_script"] == bootstrap
            for name in gitlab
            # The aggregate runs no repository code: it reads no source and produces no artifact,
            # so the supply manifest binds nothing for it. Its contract is asserted on its own.
            if name.startswith("ethos:") and name != "ethos:hosted-checks"
        )
        assert gitlab["ethos:verify"]["image"] == gitlab["ethos:npm"]["image"]
        assert "build/artifacts/python/" not in gitlab["ethos:verify"]["artifacts"]["paths"]


def test_hosted_pipeline_does_not_launch_nonexecuted_provider_observation(github, gitlab) -> None:
    """Hosted jobs must not spend a Nox startup on an unclaimed dry-run envelope."""
    github_commands = [step.get("run", "") for step in github["jobs"]["quality"]["steps"]]
    gitlab_commands = gitlab["ethos:verify"]["script"]
    assert all("-s hosted_observation" not in command for command in github_commands)
    assert all("-s hosted_observation" not in command for command in gitlab_commands)
    assert "ETHOS_HOSTED_OBSERVATION_EXECUTE" not in github["jobs"]["quality"].get("env", {})
    assert "ETHOS_HOSTED_OBSERVATION_EXECUTE" not in gitlab["ethos:verify"].get("variables", {})


def test_one_aggregate_check_expects_each_per_push_job_to_end_as_its_condition_says(github) -> None:
    jobs = github["jobs"]
    # The external link job observes sites the repository does not own: it reports, is allowed to
    # fail on both providers, and the aggregate neither needs it nor reads its result.
    # A required suite leg runs only in a full run, so a push expects it skipped.
    suites = ("suite-linux-x64-py314",)
    needed = ("commit-policy", "host-conformance", "quality", *suites)
    assert jobs["external-links"]["continue-on-error"] is True
    aggregate = jobs["hosted-checks"]
    assert (aggregate["name"], aggregate["needs"]) == ("hosted checks", list(needed))
    assert aggregate["if"].startswith("${{ always() && ")
    assert not {"verify", "package"} & set(jobs)
    assert not any("needs" in jobs[name] for name in needed)
    # A job whose condition holds must succeed; elsewhere it must have been skipped.
    expected = " && ".join(
        f"needs.{name}.result == (({jobs[name]['if'][4:-3]}) && 'success' || 'skipped')"
        for name in needed
    )
    head = (
        "(inputs.qualify_head == '' || inputs.qualify_head == github.sha)"
        " && (inputs.rehearse_head == '' || inputs.rehearse_head == github.sha)"
    )
    results, qualified = aggregate["steps"]
    assert results["env"] == {"EXPECTED": f"${{{{ {expected} }}}}"}
    assert qualified["env"] == {"QUALIFIED": f"${{{{ {head} }}}}"}
    for step in (results, qualified):
        (variable,) = step["env"]
        for value in ("true", "false", ""):
            observed = run_command(
                ROOT,
                ("bash", "-c", step["run"]),
                env=os.environ | {variable: value},
                timeout=seconds("tool"),
            )
            assert (observed.returncode == 0) == (value == "true")


def test_integration_events_transport_exact_commit_range_coordinates(github, gitlab) -> None:
    github_steps = {
        step["name"]: step for step in github["jobs"]["commit-policy"]["steps"] if "name" in step
    }
    for event, name, fields in (
        ("push", "Admit pushed commit range", ("ref", "sha", "event.before")),
        ("pull_request", "Admit pull request commit range", ("base.ref", "head.sha", "base.sha")),
    ):
        prefix = "github" if event == "push" else "github.event.pull_request"
        coordinates = [f"${{{{ {prefix}.{field} }}}}" for field in fields]
        if event == "pull_request":
            coordinates[0] = "refs/heads/" + coordinates[0]
        step = github_steps[name]
        assert step["if"] == f"github.event_name == '{event}'"
        variables = ("TARGET_REF", "PROPOSED_HEAD", "REMOTE_HEAD")
        assert step["env"] == dict(zip(variables, coordinates, strict=True))
        assert _range_coordinates(step["run"]) == (
            *(f"${{{variable}}}" for variable in variables),
            "origin",
        )
    fetch = github_steps["Fetch the pushed range remote head"]
    assert fetch["if"] == (
        "github.event_name == 'push' && github.event.before != "
        "'0000000000000000000000000000000000000000'"
    )
    assert fetch["env"] == {"REMOTE_HEAD": "${{ github.event.before }}"}
    assert fetch["run"] == (
        'git cat-file -e "${REMOTE_HEAD}^{commit}" 2>/dev/null '
        '|| git fetch --no-tags origin "${REMOTE_HEAD}" || true'
    )
    gitlab_job = gitlab["ethos:commit-policy"]
    assert gitlab_job["variables"] == {"GIT_STRATEGY": "clone"}
    rules = gitlab_job["rules"]
    mr = "CI_MERGE_REQUEST"
    fields = (
        ("CI_COMMIT_BRANCH", "CI_COMMIT_SHA", "CI_COMMIT_BEFORE_SHA"),
        (f"{mr}_TARGET_BRANCH_NAME", f"{mr}_SOURCE_BRANCH_SHA", f"{mr}_TARGET_BRANCH_SHA"),
        (f"{mr}_TARGET_BRANCH_NAME", "CI_COMMIT_SHA", f"{mr}_DIFF_BASE_SHA"),
    )
    expected = [
        (f"refs/heads/${{{ref}}}", f"${{{head}}}", f"${{{base}}}") for ref, head, base in fields
    ]
    assert [tuple(rule.get("variables", {}).values()) for rule in rules] == [*expected, ()]
    assert rules[-1] == {"when": "never"}
    fetch, policy, backstop = gitlab_job["script"]
    assert fetch == (
        'git cat-file -e "${ETHOS_COMMIT_REMOTE_HEAD}^{commit}" 2>/dev/null '
        '|| git fetch --no-tags origin "${ETHOS_COMMIT_REMOTE_HEAD}" || true'
    )
    assert _range_coordinates(policy) == (
        "${ETHOS_COMMIT_TARGET_REF}",
        "${ETHOS_COMMIT_PROPOSED_HEAD}",
        "${ETHOS_COMMIT_REMOTE_HEAD}",
        "origin",
    )
    # The GitLab job alone carries the peer identity backstop, right after the policy step.
    assert backstop == policy.replace(" commit-range ", " commit-range --check peer-identity ", 1)
    assert "peer-identity" not in yaml.safe_dump(github)
    provider_text = yaml.safe_dump({"github": github, "gitlab": gitlab})
    assert all(token not in provider_text for token in ("rev-list", "subject_pattern"))


def test_hosted_runtime_versions_are_checked_projections_of_native_owners(github, gitlab):
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())
    mise = tomllib.loads((ROOT / ".config/mise/config.toml").read_text())
    declaration = tomllib.loads((ROOT / owner.CONFIG_RELATIVE_PATH).read_text())
    assert declaration["compiler"]["inputs"]["mise"] == ".config/mise/config.toml"
    uv_version = next(
        item.removeprefix("uv>=")
        for item in project["dependency-groups"]["dev"]
        if item.startswith("uv>=")
    )
    steps = [step for job in github["jobs"].values() for step in job["steps"]]
    assert {
        step["with"]["version"]
        for step in steps
        if step.get("uses", "").startswith("astral-sh/setup-uv@")
    } == {uv_version}
    npm_job = gitlab["ethos:npm"]
    assert npm_job["variables"]["NODE_VERSION"] == mise["tools"]["node"]
    assert npm_job["script"][-1] == (
        "uv run --frozen --offline --no-sync python -m nox -s javascript_tests"
    )
    images = {
        job["image"]
        for job in gitlab.values()
        if isinstance(job, dict) and isinstance(job.get("image"), str)
    }
    (image,) = images
    assert "@sha256:" in image


def test_host_conformance_receives_native_python_supply_before_activation(github, gitlab) -> None:
    job = github["jobs"]["host-conformance"]
    github_steps = job["steps"]
    setup_uv = next(
        step for step in github_steps if str(step.get("uses", "")).startswith("astral-sh/setup-uv@")
    )
    commands = [str(step.get("run", "")) for step in github_steps]

    assert not any("actions/setup-python@" in str(step.get("uses", "")) for step in github_steps)
    assert job["env"]["UV_PYTHON_INSTALL_DIR"] == "${{ github.workspace }}/build/runtime/python"
    assert setup_uv["with"]["python-version"] == "${{ matrix.python }}"
    preparation = [
        "uv python install --no-bin ${{ matrix.python }}",
        "uv sync --locked --no-install-project --group dev",
        "uv run --no-sync python -B tools/ci/toolchain/native.py --root . --mise vale",
        "uv sync --locked --group dev",
        "uv run --frozen python -m nox -s host_conformance",
        "uv run --frozen python -m nox -s javascript_tests",
    ]
    assert [command for command in commands if command in preparation] == preparation
    npm_sync = next(command for command in commands if "ci --ignore-scripts" in command)
    assert (
        commands.index(preparation[1]) < commands.index(preparation[2]) < commands.index(npm_sync)
    )
    assert commands.index(npm_sync) < commands.index(preparation[3])

    gitlab_job = gitlab["ethos:host-conformance"]
    assert gitlab_job["stage"] == "verify"
    assert gitlab_job["script"] == [
        "uv run --frozen --offline --no-sync python -m nox -s host_conformance"
    ]


def test_hosted_cache_roots_do_not_move_with_child_working_directories(github, gitlab) -> None:
    workspace_cache = "${{ github.workspace }}/build/runtime/tool-cache/"
    assert github["env"]["UV_CACHE_DIR"] == workspace_cache + "uv"
    assert github["env"]["ETHOS_CI_TOOL_CACHE_DIR"] == workspace_cache + "ci-tools"
    assert gitlab["variables"]["UV_CACHE_DIR"].startswith("/")
    assert gitlab["variables"]["ETHOS_CI_TOOL_CACHE_DIR"].startswith("/")


def test_full_proof_owns_github_workflow_syntax_before_hosted_execution() -> None:
    declaration = tomllib.loads(repository_registry_path().read_text(encoding="utf-8"))
    gates = {gate["id"]: gate for gate in declaration["gates"]}

    assert declaration["proof_sets"]["full"].count("github-workflow-syntax") == 1
    gate = gates["github-workflow-syntax"]
    assert gate["command"] == ["{python}", "-m", "tools.ci.ci_projection"]
    assert "depends_on" not in gate
    assert gate["writes_files"] is False
    assert gate["network_policy"] == "offline"


def test_github_action_pins_are_unique_full_commit_ids(github) -> None:
    pins: dict[str, str] = {}
    for step in (step for job in github["jobs"].values() for step in job["steps"]):
        if "uses" in step:
            action, commit = step["uses"].split("@")
            assert re.fullmatch(r"[0-9a-f]{40}", commit)
            assert pins.setdefault(action, commit) == commit
    assert pins


def test_native_projection_cli_is_deterministic_and_read_only(tmp_path):
    """The real CLI emits the exact two committed projections without rewriting them."""
    command = (".venv/bin/python", "tools/ci/ci_templates.py", "check-templates", "--render")
    expected = {
        item["projection"]: (ROOT / item["projection"]).read_text() for item in projection_entries()
    }
    first = run_command(ROOT, command, timeout=seconds("tool"), check=True).stdout
    assert first == run_command(ROOT, command, timeout=seconds("tool"), check=True).stdout
    assert json.loads(first) == expected
    assert all((ROOT / path).read_text() == text for path, text in expected.items())
    with pytest.raises((ValueError, FileNotFoundError)):
        compile_providers(tmp_path)


def _offline_generation(root, command, **kwargs):
    """Allow native local compilation but reject a network-bearing generation call."""
    if "install-script" in command:
        message = "unexpected_network_generation"
        raise ValueError(message)
    return run_command(root, command, **kwargs)


@pytest.mark.parametrize(
    ("fault", "target", "old", "new"),
    [
        ("none", "output", "", ""),
        ("drift", "output", "name: ETHOS CI", "name: Unapproved"),
        ("byte-drift", "output", None, "\n"),
        ("self-certified", "output", "name: ETHOS CI", "name: Unapproved"),
        ("malformed", "model", None, "invalid: ["),
        ("missing", "model", None, None),
        ("unformatted", "model", 'name: "ETHOS CI"', 'name:    "ETHOS CI"'),
        ("missing-output", "output", None, None),
        ("bootstrap-version", "mise", MISE_FLOOR, "0.0.0"),
        ("bootstrap-lock", "declaration", "linux-arm64 =", "linux-unsupported ="),
    ],
)
def test_cue_owner_requires_native_semantics_without_parallel_templates(
    tmp_path, monkeypatch, capsys, fault, target, old, new, ci_materials
):
    """Offline native consumers reject forged projections and unbound supply."""
    config, materials = ci_materials
    files = dict(materials)
    monkeypatch.setattr(native, "run_command", _offline_generation)
    model, output = config["compiler"]["source"], config["projection"][0]["projection"]
    relative = {
        "model": model,
        "output": output,
        "declaration": owner.CONFIG_RELATIVE_PATH,
        "mise": config["compiler"]["supply"]["config"],
    }[target]
    if new is None:
        files.pop(relative)
    elif fault == "byte-drift":
        files[relative] += new
    else:
        files[relative] = files[relative].replace(old, new) if old is not None else new
    if fault == "self-certified":
        files[model] = run_command(
            ROOT,
            (str(locked_tool(ROOT, "cue")), "fmt", "-"),
            stdin=files[model]
            + (
                "\ncompiled: observations: compiled.providers\n"
                'compiled: rendered: {github: "forged", gitlab: "forged"}\n'
            ),
            timeout=seconds("tool"),
            check=True,
        ).stdout
    for relative, content in files.items():
        destination = tmp_path / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content)
    monkeypatch.setattr(owner, "ROOT", tmp_path)
    monkeypatch.setattr(owner, "CONFIG_PATH", tmp_path / owner.CONFIG_RELATIVE_PATH)
    assert (owner.check_templates(json_output=True) == 0) is (fault == "none")
    report = json.loads(capsys.readouterr().out)
    if fault in {"drift", "self-certified", "byte-drift"} or fault.startswith("bootstrap"):
        provider = "github" if fault == "byte-drift" else "compiler"
        reason = (
            "mise_executable_record_invalid"
            if fault.startswith("bootstrap")
            else f"projection byte drift: {output}"
            if fault == "byte-drift"
            else "cue_projection_drift"
        )
        assert report["failures"][0] == {"provider": provider, "reason": reason}
        assert len(report["failures"]) == (3 if fault == "bootstrap-missing" else 1)


@pytest.mark.parametrize(
    ("fault", "error"),
    [
        ("none", None),
        ("missing-lock", ".config/mise/mise.lock"),
        ("version-drift", "mise_supply_unavailable"),
        ("project-hook", None),
        ("native-version", "cue_version_mismatch"),
        ("providers", "cue_projection_providers_mismatch"),
        ("compile", "cue_compilation_failed"),
    ],
)
def test_cue_compiler_consumes_exact_locked_supply(tmp_path, fault, error, ci_materials):
    """Missing or mismatched locks cannot be repaired by ambient installed tools."""
    config, materials = ci_materials
    files, compiler = dict(materials), config["compiler"]
    if fault == "missing-lock":
        files.pop(compiler["supply"]["lock"])
    elif fault in {"version-drift", "native-version"}:
        supply_config = files[compiler["supply"]["config"]]
        declared = re.search(r'^cue = "([^"]+)"', supply_config, flags=re.MULTILINE)
        assert declared is not None
        drifted = "0.0.1" if declared.group(1) != "0.0.1" else "0.0.2"
        files[compiler["supply"]["config"]] = supply_config.replace(
            declared.group(0), f'cue = "{drifted}"'
        )
    elif fault == "project-hook":
        files[compiler["supply"]["config"]] += '\n[hooks]\nenter = "touch FORBIDDEN"\n'
    executable = (
        locked_tool(ROOT, "cue") if fault in {"native-version", "providers", "compile"} else None
    )
    if fault == "providers":
        files[compiler["source"]] += "\ncompiled: providers: unexpected: {}\n"
    elif fault == "compile":
        files[compiler["source"]] = "invalid: ["
    before = dict(files)
    original_paths = tuple(tmp_path.iterdir())
    if error:
        with pytest.raises((ValueError, KeyError), match=error):
            compile_projections(tmp_path, owner.CONFIG_RELATIVE_PATH, files, executable=executable)
    else:
        assert set(compile_projections(tmp_path, owner.CONFIG_RELATIVE_PATH, files)) == {
            "github",
            "gitlab",
        }
    assert files == before
    assert tuple(tmp_path.iterdir()) == original_paths
