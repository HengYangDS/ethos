"""Quality-gate implementations consumed by the typed registry."""

import argparse
import json
import logging
import os
import shutil
import subprocess
import sys
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
from typing import cast

from ethos.adapters.repo.git_object import observe_git_object
from ethos.adapters.repo.release import release_tag_name
from ethos.adapters.repo.runtime.interpreter import PYTHON_FLAGS
from tools.ci.toolchain.environment import ProjectRuntime

if TYPE_CHECKING:
    from tools.ci.session import Session

ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ProjectRuntime.discover(ROOT)
RUFF_CACHE = ROOT / "build/runtime/tool-cache/ruff"
PRE_COMMIT_CONFIG = ".config/checks/pre-commit/.pre-commit-config.yaml"
GITLEAKS_CONFIG = ROOT / ".config/checks/gitleaks/gitleaks.toml"

# Nox prints every record at debug level, and in-process providers parse Markdown with
# markdown-it, which logs each block rule it tries there.
logging.getLogger("markdown_it").setLevel(logging.INFO)

PUBLIC_SESSIONS = (
    "lint",
    "format",
    "format_check",
    "fix",
    "build",
    "install_smoke",
    "release_journey",
    "host_conformance",
    "dependencies",
    "vulnerabilities",
    "supply_chain",
    "release_binary_scan",
    "ci_templates",
    "architecture_projection",
    "format_selection",
    "repository_hygiene",
    "prose",
    "secrets",
    "markdown_lint",
    "javascript_lint",
    "javascript_tests",
    "asset_validation",
    "config_quality",
    "hosted_observation",
    "hosted_verification",
    "suite_leg",
    "external_links",
    "module_layout",
    "product_boundary",
    "import_boundaries",
    "schemas",
)


def tracked_files(*patterns: str) -> tuple[str, ...]:
    """Return the tracked files matching `patterns` that still exist in the worktree."""
    output = subprocess.check_output(("git", "ls-files", "-z", *patterns), cwd=ROOT)
    paths = tuple(item.decode() for item in output.split(b"\0") if item)
    return tuple(path for path in paths if (ROOT / path).is_file())


def _python_paths(session: Session) -> tuple[str, ...]:
    output = cast(
        "str",
        session.run(
            "git",
            "ls-files",
            "--cached",
            "--others",
            "--exclude-standard",
            "-z",
            "*.py",
            "*.pyi",
            silent=True,
        ),
    )
    paths = tuple(path for path in output.split("\0") if path and (ROOT / path).is_file())
    if not paths:
        message = "no candidate Python files found for Ruff"
        raise RuntimeError(message)
    return paths


def _host(session: Session, name: str) -> None:
    head = cast("str", session.run("git", "rev-parse", "HEAD", silent=True)).strip()
    session.run(
        sys.executable,
        "-m",
        "ethos.cli",
        "prove",
        "--host",
        "--execute",
        "--gate",
        name,
        "--expect-head",
        head,
        "--json",
    )


def source_format(session: Session) -> None:
    """Project native preview or explicitly authorized fixing without owning format policy."""
    _source_format(session, checking=False)


def format_check(session: Session) -> None:
    """Check the exact same selected native postimages without source writes."""
    _source_format(session, checking=True)


def _source_format(session: Session, *, checking: bool) -> None:
    session.run(
        str(RUNTIME.python),
        "-B",
        "-m",
        "ethos.cli",
        "lane",
        "format",
        "--root",
        str(ROOT),
        *(("--check",) if checking else ()),
        *session.posargs,
        "--json",
    )


SESSION_IMPLEMENTATIONS = {"format": source_format}


def fix(session: Session) -> None:
    """Project explicit fixing through the native source-format admission owner."""
    head = cast("str", session.run("git", "rev-parse", "HEAD", silent=True)).strip()
    session.run(
        str(RUNTIME.python),
        "-B",
        "-m",
        "ethos.cli",
        "lane",
        "format",
        "--root",
        str(ROOT),
        "--apply",
        "--authorize",
        "--expect-head",
        head,
        *session.posargs,
        "--json",
    )


def lint(session: Session) -> None:
    paths = _python_paths(session)
    RUFF_CACHE.mkdir(parents=True, exist_ok=True)
    common = ("--cache-dir", str(RUFF_CACHE), "--config", ".config/checks/ruff/ruff.toml")
    executable = RUNTIME.script("ruff")
    session.run(executable, "check", "--ignore-noqa", *common, *paths)
    session.run(executable, "format", *common, "--check", *paths)


def _release_tag(head: str, *, rehearsal: bool) -> str:
    """Name the tag this checkout carries, so a hosted build admits its signed bytes.

    The committed version names the tag; a local build that has not tagged the head yet keeps
    the repository-proof path, exactly as it did before the option was removed.
    """
    if not head or rehearsal:
        return ""
    name = release_tag_name(RUNTIME.root, head)
    observed = observe_git_object(RUNTIME.root, f"refs/tags/{name}", "annotated-tag")
    return name if observed["peeled_commit"] == head else ""


def build(session: Session) -> None:
    owner = import_module("tools.ci.delivery.pipeline")
    head = owner.release_build_head(tuple(session.posargs))
    rehearsal = owner.release_build_rehearsal(tuple(session.posargs))
    if head:
        import_module("tools.ci.dependency_audit").run(
            session, root=RUNTIME.root, scope="production-release"
        )
    owner.DeliveryPipeline.from_runtime(RUNTIME).build(
        session,
        release_head=head,
        release_tag=_release_tag(head, rehearsal=rehearsal),
        rehearse=rehearsal,
    )


def install_smoke(session: Session) -> None:
    owner = import_module("tools.ci.delivery.pipeline")
    parser = argparse.ArgumentParser(add_help=False, exit_on_error=False)
    parser.add_argument("--predecessor-runtime", type=Path)
    options, remaining = parser.parse_known_args(tuple(session.posargs))
    head = owner.release_build_head(tuple(remaining))
    rehearsal = owner.release_build_rehearsal(tuple(remaining))
    if head:
        import_module("tools.ci.dependency_audit").run(
            session, root=RUNTIME.root, scope="production-release"
        )
    owner.DeliveryPipeline.from_runtime(RUNTIME).prove_install(
        session,
        release_head=head,
        release_tag=_release_tag(head, rehearsal=rehearsal),
        rehearse=rehearsal,
        predecessor=options.predecessor_runtime,
    )


def release_journey(session: Session) -> None:
    parser = argparse.ArgumentParser(add_help=False, exit_on_error=False)
    subject = parser.add_mutually_exclusive_group(required=True)
    subject.add_argument("--tag", default="")
    subject.add_argument("--rehearse", type=Path, default=None)
    parser.add_argument("--previous", default="")
    parser.add_argument("--classes-only", action="store_true")
    options = parser.parse_args(tuple(session.posargs))
    if options.rehearse is not None and options.previous:
        session.error("a rehearsal reads its predecessors from its head; --previous names a tag's")
    previous = tuple(name.strip() for name in options.previous.split(",") if name.strip())
    import_module("tools.ci.delivery.acceptance.journey").run(
        session,
        tag=options.tag,
        previous=previous,
        classes_only=options.classes_only,
        assembly=options.rehearse,
    )


def host_conformance(session: Session) -> None:
    import_module("tools.ci.delivery.pipeline").DeliveryPipeline.from_runtime(RUNTIME).prove_host(
        session
    )


def dependencies(session: Session) -> None:
    import_module("tools.ci.dependency_hygiene").run(session)


def vulnerabilities(session: Session) -> None:
    owner = import_module("tools.ci.dependency_audit")
    owner.run(session, root=RUNTIME.root, scope=owner.requested_scope(tuple(session.posargs)))


def supply_chain(session: Session) -> None:
    import_module("tools.ci.release_supply_chain").run(session)


def release_binary_scan(session: Session) -> None:
    import_module("tools.ci.release_binary_scan").run(session)


def ci_templates(session: Session) -> None:
    if import_module("tools.ci.ci_projection").check_templates(json_output=True):
        session.error("CI provider projections differ from their owners")


def architecture_projection(session: Session) -> None:
    if import_module("tools.ci.architecture_projection").main():
        session.error("architecture projections differ from their owner")


def format_selection(session: Session) -> None:
    if import_module("tools.ci.format_selection").main():
        session.error("format selection policy did not pass")


def repository_hygiene(session: Session) -> None:
    failures = import_module("tools.ci.repository_hygiene").audit(ROOT)
    if failures:
        session.error("repository hygiene failed:\n" + "\n".join(failures))


def prose(session: Session) -> None:
    report = import_module("ethos.adapters.gates.tool").prose_report(ROOT)
    session.log(json.dumps(report))
    if report["verdict"] != "pass":
        session.error("native spelling did not pass")


def secrets(session: Session) -> None:
    """Scan a mirror of the tracked files with Gitleaks and the declared policy.

    Secret scanning is a source-quality gate: ignored caches and local evidence
    cannot fail it, while a tracked finding fails it deterministically.
    """
    gitleaks = import_module("tools.ci.toolchain.native").supply_tool(ROOT, "gitleaks") / "gitleaks"
    if not gitleaks.is_file():
        session.error(f"locked gitleaks is missing: {gitleaks}")
    report = ROOT / "build/evidence/quality/secrets/report.json"
    report.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="ethos-gitleaks-") as directory:
        mirror = Path(directory) / "tracked"
        _mirror_tracked(mirror)
        session.run(
            str(gitleaks),
            "dir",
            str(mirror),
            "--config",
            str(GITLEAKS_CONFIG),
            "--redact",
            "--report-format",
            "json",
            "--report-path",
            str(report),
        )


def _mirror_tracked(target: Path) -> None:
    """Copy every tracked file into target, keeping symbolic links as links."""
    listed = subprocess.check_output(("git", "ls-files", "-z"), cwd=ROOT)
    for raw in listed.split(b"\0"):
        if not raw:
            continue
        relative = os.fsdecode(raw)
        source, destination = ROOT / relative, target / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        if source.is_symlink():
            destination.symlink_to(source.readlink())
        elif source.is_file():
            # A fresh copy: a cleaner of old temporary files cannot empty the scan.
            shutil.copy(source, destination)


def markdown_lint(session: Session) -> None:
    report = import_module("ethos.adapters.gates.tool").markdown_lint_report(ROOT)
    session.log(json.dumps(report))
    if report["verdict"] != "pass":
        session.error("native Markdown format and semantic lint did not pass")


def config_quality(session: Session) -> None:
    report = import_module("ethos.adapters.gates.configuration").configuration_report(
        ROOT, paths=tuple(session.posargs)
    )
    session.log(json.dumps(report))
    if report["verdict"] != "pass":
        session.error("configuration quality failed: " + str(report["required_gaps"]))
    if not session.posargs or PRE_COMMIT_CONFIG in session.posargs:
        session.run(RUNTIME.script("pre-commit"), "validate-config", PRE_COMMIT_CONFIG)


def hosted_observation(session: Session) -> None:
    execute = os.environ.get("ETHOS_HOSTED_OBSERVATION_EXECUTE") == "1"
    result = import_module("tools.ci.hosted_observation").capture_observation(execute=execute)
    if execute and result:
        session.error("hosted provider observation failed")


def hosted_verification(session: Session) -> None:
    """Execute and bind the full hosted proof of HEAD, or of the one expected head given."""
    if len(session.posargs) > 1:
        session.error("usage: nox -s hosted_verification [-- expected-head]")
    owner = import_module("tools.ci.hosted_verification")
    status = owner.run(ROOT, session.posargs[0] if session.posargs else None)
    if status:
        session.error(f"hosted verification failed with exit status {status}")


def suite_leg(session: Session) -> None:
    """Repeat the suite on this interpreter through the shipped probe, deciding no floor.

    The caller names the test gate's deadline in seconds. The probe copies the leg's JUnit and
    coverage reports to the native output root; the log names the interpreter, which is the
    suite's, and shows how the run ended.
    """
    (deadline,) = session.posargs
    # The probe finds Mise on PATH, and a hosted job keeps the staged one in the tool cache.
    mise = import_module("tools.ci.toolchain.native").prepare_mise(ROOT)
    os.environ["PATH"] = os.pathsep.join((str(mise.parent), os.environ.get("PATH", "")))
    probe = import_module("ethos.adapters.gates.python_quality").behavior_report
    # One deadline bounds the leg's sync and its suite together, as a gate's scope does.
    with import_module("ethos.adapters.process").command_scope(timeout_seconds=float(deadline)):
        report = probe(ROOT, timeout_seconds=float(deadline), leg=True)
    native = cast("dict[str, str]", report.get("native", {}))
    ending = native.get("stdout", "")[-4000:] + native.get("stderr", "")[-4000:]
    session.log(f"Python {sys.version}\n{ending}")
    if report["verdict"] != "pass":
        # A refusal before pytest starts has no output to log: its diagnostics say why.
        diagnostics = report.get("diagnostics")
        why = f" {diagnostics}" if diagnostics else ""
        session.error(f"suite leg failed: {report['required_gaps']}{why}")


def external_links(session: Session) -> None:
    """Observe external link health for HEAD and keep the observation as evidence."""
    head = cast("str", session.run("git", "rev-parse", "HEAD", silent=True)).strip()
    report = ROOT / "build/evidence/quality/external-links/report.json"
    report.parent.mkdir(parents=True, exist_ok=True)
    with report.open("wb") as stream:
        completed = subprocess.run(
            (
                *(sys.executable, *PYTHON_FLAGS, "-m", "ethos.cli", "prove", "--host", "--execute"),
                *("--gate", "external-links", "--expect-head", head, "--json"),
            ),
            cwd=ROOT,
            stdout=stream,
            check=False,
        )
    if completed.returncode:
        session.error(f"external link observation failed with exit status {completed.returncode}")


def module_layout(session: Session) -> None:
    _host(session, "module-layout")


def product_boundary(session: Session) -> None:
    _host(session, "product-boundary")


def import_boundaries(session: Session) -> None:
    cache = ROOT / "build/runtime/tool-cache/import-linter"
    cache.mkdir(parents=True, exist_ok=True)
    session.run(
        RUNTIME.script("lint-imports"),
        "--cache-dir",
        str(cache),
        "--config",
        ".config/checks/import-linter/import-linter.toml",
        env={"PYTHONPATH": str(ROOT / "src")},
    )


def schemas(session: Session) -> None:
    origins = import_module("ethos.adapters.repo.content.observation").observed_document_origins(
        ROOT
    )
    # The gate provider and the audit judge the ceiling with these two answers; a caller that
    # leaves them out reports a generated page as over the ceiling while the gate exempts it.
    tracked = tuple(import_module("ethos.adapters.repo.git").git_files(ROOT, "*.md"))
    marks = import_module("ethos.adapters.repo.git_attributes").bound_received_paths(ROOT, tracked)
    report = import_module("ethos.repository.policy.schema").schema_validation_report(
        ROOT,
        tracked_documents=tracked,
        received_documents=marks,
        retained_origins=origins,
    )
    session.log(json.dumps(report, sort_keys=True))
    if report["verdict"] != "pass":
        session.error("schema validation failed: " + ", ".join(report["required_gaps"]))


def javascript_tests(session: Session) -> None:
    """Execute JavaScript behavior under V8 coverage with locked tools and disposable npm state.

    The JUnit and lcov reports go to the runner's native output root when it supplies one.
    """
    node, npm = RUNTIME.npm_command()
    supply = RUNTIME.node_package_supply()
    with TemporaryDirectory(prefix="ethos-javascript-tests-") as scratch:
        reports = Path(os.environ.get("ETHOS_NATIVE_OUTPUT_DIR") or scratch)
        session.run(
            node,
            str(supply / "c8/bin/c8.js"),
            "--reporter=lcovonly",
            f"--reports-dir={reports}",
            f"--temp-directory={Path(scratch) / 'raw'}",
            "--include=src/**/*.mjs",
            node,
            "--test",
            "--test-reporter=junit",
            f"--test-reporter-destination={reports / 'javascript-junit.xml'}",
            "--test-reporter=spec",
            "--test-reporter-destination=stdout",
            *tracked_files("*.test.mjs"),
            env={
                "PATH": os.pathsep.join((str(Path(node).parent), os.environ.get("PATH", ""))),
                "ETHOS_NODE_PACKAGE_SUPPLY": str(supply),
                "npm_execpath": npm,
                "npm_config_cache": str(Path(scratch) / "npm"),
                "npm_config_offline": "true",
                "npm_config_update_notifier": "false",
                "npm_config_audit": "false",
                "npm_config_fund": "false",
            },
        )


def javascript_lint(session: Session) -> None:
    paths = tracked_files("*.js", "*.mjs", "*.cjs")
    if paths:
        _, subjects = import_module("ethos.adapters.repo.gate_policy").observe_quality_subjects(
            ROOT, language="javascript"
        )
        paths = tuple(subject.path for subject in subjects if subject.requires_authored_analysis)
        if not paths:
            return
        analyzer = import_module("ethos.adapters.gates.javascript.analysis")
        observation = analyzer.static_observation(ROOT, paths)
        if observation["verdict"] != "pass":
            session.error(json.dumps(observation))
        _check_source_paths(session, paths)


def _check_source_paths(session: Session, paths: tuple[str, ...]) -> None:
    report = import_module("ethos.adapters.gates.formatting").source_format_report(
        ROOT, paths=paths
    )
    session.log(json.dumps(report))
    if report["verdict"] != "pass":
        session.error("native source formatting did not pass")


def asset_validation(session: Session) -> None:
    for relative in tracked_files("*.png"):
        with import_module("PIL.Image").open(ROOT / relative) as image:
            image.verify()
        session.log(f"{relative}: valid PNG")
