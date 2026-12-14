"""Attribute material changed paths to the selected official OpenSpec Change."""

import shlex
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from ethos.adapters.openspec.lifecycle.bootstrap import bootstrap_artifacts
from ethos.adapters.openspec.lifecycle.bootstrap import new_change_root_intent
from ethos.adapters.openspec.lifecycle.template_repair import other_change_template_drift
from ethos.adapters.openspec.lifecycle.template_repair import template_conformance_repair_paths
from ethos.adapters.openspec.lifecycle.validation import canonical_info_only_capabilities
from ethos.adapters.openspec.lifecycle.validation import canonical_spec_repair_paths
from ethos.adapters.openspec.lifecycle.validation import failed_validation_item
from ethos.adapters.openspec.lifecycle.validation import inherited_validation_repair_paths
from ethos.adapters.openspec.lifecycle.validation import official_regular_file
from ethos.adapters.openspec.lifecycle.validation import resolved_issue_repairs
from ethos.adapters.openspec.lifecycle.validation import strict_blocking_issue_paths
from ethos.adapters.openspec.relocation import archived_reference_repair_paths
from ethos.adapters.openspec.selection import preserved_incoming_change_paths
from ethos.adapters.openspec.template_conformance import TEMPLATE_HEADING_GAP
from ethos.contracts.semantic import Commitment
from ethos.normalization.coercion import repository_path_matches
from ethos.normalization.coercion import string_sequence
from ethos.repository.openspec.identifiers import active_change_root
from ethos.repository.openspec.identifiers import inside_active_change
from ethos.repository.openspec.identifiers import logical_change_identifier_issue
from ethos.repository.profile import INVALID_PROFILE_ERROR
from ethos.repository.profile import load_repository_profile

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


def material_change_scope_report(
    root: Path,
    *,
    changed_paths: tuple[str, ...] = (),
    active_change_names: tuple[str, ...] = (),
    selection_gap: str = "",
) -> dict[str, object]:
    """Attribute material paths when exactly one official Change owns the work."""
    paths, patterns, material, applicable = _scope_inputs(root, changed_paths)
    if not applicable:
        return _scope_report(paths, patterns, material, state="not_applicable")
    names = tuple(dict.fromkeys(active_change_names))
    if not material:
        return _scope_report(paths, patterns, material, state="no_material_paths")
    if len(names) != 1:
        gaps = (
            [selection_gap or "openspec_active_change_missing"]
            if not names
            else [f"openspec_active_change_ambiguous:{','.join(names)}"]
        )
        return _scope_report(paths, patterns, material, state="unattributed", gaps=gaps)
    change = names[0]
    owner = {"name": change, "path": f"openspec/changes/{change}"}
    covered: list[dict[str, object]] = [{"path": path, "changes": [change]} for path in material]
    return _scope_report(
        paths,
        patterns,
        material,
        changes=[owner],
        covered=covered,
        state="attributed",
    )


def prospective_change_scope_report(
    paths: tuple[str, ...],
    selected: str,
    *,
    root: Path,
    staged_tree_ref: str | None = None,
    staged_environment: Mapping[str, str] | None = None,
) -> dict[str, object]:
    """Block cross-Change authoring without blocking a proved incoming merge."""
    preserved = (
        preserved_incoming_change_paths(
            root, paths, tree_ref=staged_tree_ref, environment=staged_environment
        )
        if staged_tree_ref is not None
        else ()
    )
    # A file directly in openspec/changes/ belongs to no Change; one inside a Change has four parts.
    gaps = [
        f"openspec_change_path_mismatch:{selected}:{path}"
        for path in paths
        if (parts := PurePosixPath(path).parts)
        and len(parts) >= 4
        and parts[:2] == ("openspec", "changes")
        and parts[2] not in {"archive", selected}
        and path not in preserved
    ]
    if not gaps:
        return {}
    report = _scope_report(paths, (), paths, state="unattributed", gaps=gaps)
    report["next_action"] = (
        "select the Change that owns these paths, or omit --change and unset ETHOS_CHANGE"
    )
    return report


def official_change_bootstrap_scope_report(
    *,
    root: Path,
    official: dict[str, object],
    requested_paths: tuple[str, ...],
    requested_change: str | None = None,
) -> dict[str, object]:
    """Admit only official artifacts needed to compile the first Commitment."""
    paths = tuple(dict.fromkeys(filter(None, requested_paths)))
    if not _official_observation_available(official):
        return {}
    if requested_change is not None and any(
        path != active_change_root(requested_change)
        and not path.startswith(f"{active_change_root(requested_change)}/")
        for path in paths
    ):
        return {}
    intent = new_change_root_intent(root, official, paths)
    if intent:
        metadata = f"{active_change_root(intent)}/.openspec.yaml"
        resolved = root.resolve().as_posix()
        report = _scope_report(
            paths,
            (),
            paths,
            changes=[{"name": intent, "path": active_change_root(intent)}],
            uncovered=list(paths),
            state="official_change_bootstrap_intent",
            gaps=[f"openspec_change_metadata_prewrite_required:{intent}"],
        )
        report["next_action"] = (
            f"ethos lane prewrite --paths {shlex.quote(metadata)} "
            f"--editor-root {shlex.quote(resolved)} --require-editor-root "
            f"--root {shlex.quote(resolved)} --json"
        )
        return report
    change, outputs, next_action = bootstrap_artifacts(root, official, paths)
    if not change:
        return {}
    covered = tuple(path for path in paths if _official_artifact_path(path, outputs))
    uncovered = tuple(path for path in paths if path not in covered)
    gaps = [f"openspec_material_path_uncovered:{path}" for path in uncovered]
    if inside_active_change(uncovered, change):
        gaps.extend(_template_heading_gaps(official, change))
    report = _scope_report(
        paths,
        (),
        paths,
        changes=[{"name": change, "path": active_change_root(change)}],
        covered=[{"path": path, "changes": [change]} for path in covered],
        state="official_change_bootstrap",
        gaps=gaps,
    )
    report["authorized_paths"] = list(outputs)
    report["next_action"] = next_action
    return report


def official_validation_repair_scope_report(
    *,
    root: Path,
    head: str,
    official: dict[str, object],
    official_artifact_paths: tuple[str, ...],
    requested_paths: tuple[str, ...],
    archived: tuple[Commitment, dict[str, object]] | None = None,
    repository: Path,
) -> dict[str, object]:
    """Admit exact official files named by current strict validation or template failures.

    `repository` names where Git is read; `root` may hold only the files of another tree.
    """
    paths = tuple(dict.fromkeys(filter(None, requested_paths)))
    if not paths or not _official_observation_available(official):
        return {}
    change = str(official.get("change") or "") or (
        archived[0].id.removeprefix("change:") if archived else ""
    )
    if logical_change_identifier_issue(change):
        return {}
    state = "canonical_spec_repair"
    repair_paths = canonical_repair_paths(root, official, change=change, archived=archived)
    if not repair_paths and archived is not None:
        reference_repair = _archived_reference_repair_scope_report(
            repository,
            head=head,
            official=official,
            change=change,
            archived=archived,
            paths=paths,
        )
        if reference_repair:
            return reference_repair
    if not repair_paths:
        state = "official_change_validation_repair"
        repair_paths = _active_change_validation_repair_paths(
            root,
            official,
            change=change,
            official_artifact_paths=official_artifact_paths,
        )
    if not repair_paths and archived is None:
        state = "official_template_conformance_repair"
        repair_paths = template_conformance_repair_paths(
            root, official, change=change, official_artifact_paths=official_artifact_paths
        )
    if not repair_paths:
        return {}
    covered = tuple(path for path in paths if path in repair_paths)
    uncovered = tuple(path for path in paths if path not in repair_paths)
    gaps = [f"openspec_material_path_uncovered:{path}" for path in uncovered]
    if inside_active_change(uncovered, change):
        gaps.extend(_template_heading_gaps(official, change))
    report = _scope_report(
        paths,
        (),
        paths,
        changes=[
            {"name": change, "source": "archive_commit"}
            if archived is not None
            else {"name": change, "path": active_change_root(change)}
        ],
        covered=[{"path": path, "changes": [change]} for path in covered],
        uncovered=list(uncovered),
        state=state,
        gaps=gaps,
    )
    report["authorized_paths"] = list(repair_paths)
    # ETHOS, not the official validator, reports template drift, so its status rechecks it.
    report["next_action"] = (
        "ethos status --json"
        if state == "official_template_conformance_repair"
        else "openspec validate --all --strict --json"
    )
    return report


def _archived_reference_repair_scope_report(
    root: Path,
    *,
    head: str,
    official: dict[str, object],
    change: str,
    archived: tuple[Commitment, dict[str, object]],
    paths: tuple[str, ...],
) -> dict[str, object]:
    """Keep authored stale-link repair scoped to one verified archive effect."""
    lifecycle = official.get("lifecycle")
    binding = lifecycle.get("scope_binding") if isinstance(lifecycle, dict) else None
    if (
        not isinstance(binding, dict)
        or binding.get("state") != "post_archive_closeout"
        or binding.get("verdict") != "pass"
    ):
        return {}
    try:
        selected = archived_reference_repair_paths(
            root,
            head=head,
            change=change,
            archive_path=str(binding.get("archive_path") or ""),
            authorized_paths=tuple(string_sequence(archived[1].get("authorized_paths"))),
            requested_paths=paths,
        )
    except ValueError as error:
        report = _scope_report(
            paths, (), paths, state="archive_reference_repair_unavailable", gaps=[str(error)]
        )
        report["next_action"] = "openspec new change <name>"
        return report
    if not selected:
        return {}
    uncovered = [path for path in paths if path not in selected]
    gaps = [f"openspec_material_path_uncovered:{path}" for path in uncovered]
    report = _scope_report(
        paths,
        (),
        paths,
        changes=[{"name": change, "source": "archive_commit"}],
        covered=[{"path": path, "changes": [change]} for path in selected],
        uncovered=uncovered,
        state="archive_reference_repair",
        gaps=gaps,
    )
    report["authorized_paths"] = list(selected)
    report["next_action"] = "openspec new change <name>" if gaps else ""
    return report


def _archived_canonical_repair_paths(
    root: Path,
    official: dict[str, object],
    change: str,
    archived: tuple[Commitment, dict[str, object]],
) -> tuple[str, ...]:
    """Bind canonical findings to the verified archive's exact outputs."""
    commitment, source = archived
    gaps = string_sequence(official.get("required_gaps"))
    paths = canonical_spec_repair_paths(root, official)
    commands = official.get("commands")
    validate = commands.get("validate") if isinstance(commands, dict) else None
    failed = bool(gaps) and all(gap.startswith("openspec_validation_failed:spec:") for gap in gaps)
    info_capabilities = canonical_info_only_capabilities(official)
    if (
        commitment.id != f"change:{change}"
        or not paths
        or not isinstance(validate, dict)
        or validate.get("parse_error")
        or not (
            (failed and len(paths) == len(set(gaps)) and validate.get("exit_code") == 1)
            or (
                info_capabilities
                and validate.get("exit_code") == 0
                and paths
                == tuple(f"openspec/specs/{capability}/spec.md" for capability in info_capabilities)
            )
        )
    ):
        return ()
    for path in paths:
        if path not in string_sequence(source.get("authorized_paths")) or not official_regular_file(
            root / path
        ):
            return ()
        if failed:
            capability = path.removeprefix("openspec/specs/").removesuffix("/spec.md")
            item = failed_validation_item(official, kind="spec", identifier=capability)
            if not strict_blocking_issue_paths(item):
                return ()
    return paths


def _active_change_validation_repair_paths(
    root: Path,
    official: dict[str, object],
    *,
    change: str,
    official_artifact_paths: tuple[str, ...],
) -> tuple[str, ...]:
    """Resolve strict-blocking issue paths to unique existing official outputs."""
    if not _active_change_validation_repair_context_valid(official, change=change):
        return ()
    item = failed_validation_item(official, kind="change", identifier=change)
    issue_paths = strict_blocking_issue_paths(item)
    if issue_paths is None:
        return ()
    change_root = active_change_root(change)
    outputs = {
        path
        for path in official_artifact_paths
        if repository_path_matches(path, f"{change_root}/**") and official_regular_file(root / path)
    }
    metadata = f"{change_root}/.openspec.yaml"
    if official_regular_file(root / metadata):
        outputs.add(metadata)
    return resolved_issue_repairs(change_root, issue_paths, outputs)


def _active_change_validation_repair_context_valid(
    official: dict[str, object], *, change: str
) -> bool:
    """Require one complete selected Change and one readable failed validation."""
    validation_gap = f"openspec_validation_failed:change:{change}"
    permitted_gaps = {validation_gap, f"commitment_invalid:{change}"}
    gaps = string_sequence(official.get("required_gaps"))
    # Another Change's template drift is repaired once that Change is selected.
    permitted_gaps.update(gap for gap in gaps if other_change_template_drift(gap, change))
    if validation_gap not in gaps or any(gap not in permitted_gaps for gap in gaps):
        return False
    if not _complete_selected_change(official, change=change):
        return False
    commands = official.get("commands")
    status = commands.get("status") if isinstance(commands, dict) else None
    validate = commands.get("validate") if isinstance(commands, dict) else None
    status_payload = status.get("json") if isinstance(status, dict) else None
    validate_payload = validate.get("json") if isinstance(validate, dict) else None
    return bool(
        isinstance(status, dict)
        and status.get("exit_code") == 0
        and not status.get("parse_error")
        and isinstance(status_payload, dict)
        and status_payload.get("changeName") == change
        and isinstance(validate, dict)
        and validate.get("exit_code") == 1
        and not validate.get("parse_error")
        and isinstance(validate_payload, dict)
    )


def canonical_repair_context_valid(
    official: dict[str, object], *, change: str, exact_repair_gaps: tuple[str, ...] = ()
) -> bool:
    """Require one valid selected Change and no non-repair governance gap."""
    gaps = string_sequence(official.get("required_gaps"))
    if (
        not _official_observation_available(official)
        or not gaps
        or any(
            gap not in exact_repair_gaps
            and not gap.startswith(
                (
                    "openspec_validation_failed:spec:",
                    "openspec_validation_failed:change:",
                    "openspec_validation_issue:INFO:spec:",
                )
            )
            for gap in gaps
        )
    ):
        return False
    projected = official.get("commitment")
    if not isinstance(projected, dict):
        return False
    try:
        commitment = Commitment.model_validate(projected)
    except ValueError:
        return False
    return commitment.id == f"change:{change}" and _complete_selected_change(
        official, change=change
    )


def _complete_selected_change(official: dict[str, object], *, change: str) -> bool:
    """Require exactly the selected Change in the lifecycle, with every artifact complete."""
    lifecycle = official.get("lifecycle")
    changes = lifecycle.get("changes") if isinstance(lifecycle, dict) else None
    if not isinstance(changes, list) or len(changes) != 1 or not isinstance(changes[0], dict):
        return False
    selected = changes[0]
    artifacts = selected.get("artifacts")
    return bool(
        selected.get("name") == change
        and not string_sequence(selected.get("required_gaps"))
        and isinstance(artifacts, list)
        and artifacts
        and all(
            isinstance(artifact, dict) and artifact.get("status") in {"done", "skipped"}
            for artifact in artifacts
        )
    )


def _official_observation_available(official: dict[str, object]) -> bool:
    cli = official.get("official_cli")
    commands = official.get("commands")
    if not isinstance(cli, dict) or cli.get("available") is not True:
        return False
    if not isinstance(commands, dict):
        return False
    listed = commands.get("list")
    return bool(
        isinstance(listed, dict)
        and listed.get("exit_code") == 0
        and not listed.get("parse_error")
        and isinstance(listed.get("json"), dict)
    )


def canonical_active_repair_paths(
    root: Path, official: dict[str, object], *, change: str
) -> tuple[str, ...]:
    """Expose only validated active-Change repairs to prewrite and status."""
    if not canonical_repair_context_valid(official, change=change):
        return ()
    canonical = canonical_spec_repair_paths(root, official)
    inherited = inherited_validation_repair_paths(root, official, change=change)
    return tuple(dict.fromkeys((*canonical, *inherited))) if inherited is not None else ()


def canonical_repair_paths(
    root: Path,
    official: dict[str, object],
    *,
    change: str,
    archived: tuple[Commitment, dict[str, object]] | None = None,
) -> tuple[str, ...]:
    """Select the same exact canonical repair paths for readers and prewrite."""
    selected = change or (archived[0].id.removeprefix("change:") if archived else "")
    paths = canonical_active_repair_paths(root, official, change=selected)
    if not paths and archived is not None:
        paths = _archived_canonical_repair_paths(root, official, selected, archived)
    return paths


def canonical_repair_action(
    root: Path,
    official: dict[str, object],
    *,
    change: str,
    archived: tuple[Commitment, dict[str, object]] | None,
) -> str:
    """Render the first exact corrective prewrite selected by scope admission."""
    paths = canonical_repair_paths(root, official, change=change, archived=archived)
    if not paths:
        return ""
    resolved = shlex.quote(root.resolve().as_posix())
    return (
        f"ethos lane prewrite --paths {shlex.quote(paths[0])} "
        f"--editor-root {resolved} --require-editor-root --root {resolved} --json"
    )


def _official_artifact_path(path: str, outputs: tuple[str, ...]) -> bool:
    return any(repository_path_matches(path, output) for output in outputs)


def _template_heading_gaps(official: dict[str, object], change: str) -> list[str]:
    """Return the selected Change's template-heading gaps that status already computed.

    Prewrite names them beside the uncovered path, so a writer repairs headings and
    coverage in one pass; `template_conformance.py` stays the one owner of the rule.
    """
    return [
        gap
        for gap in string_sequence(official.get("required_gaps"))
        if gap.startswith(TEMPLATE_HEADING_GAP) and not other_change_template_drift(gap, change)
    ]


def _scope_inputs(
    root: Path, changed_paths: tuple[str, ...]
) -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...], bool]:
    paths = tuple(dict.fromkeys(filter(None, changed_paths)))
    profile = load_repository_profile(root)
    if profile.state == "invalid":
        raise ValueError(INVALID_PROFILE_ERROR)
    policy = profile.declaration.openspec if profile.declaration else None
    patterns = policy.material_paths if policy else ()
    material = tuple(
        path for path in paths if any(repository_path_matches(path, glob) for glob in patterns)
    )
    return paths, patterns, material, policy is not None


def _scope_report(
    paths: tuple[str, ...],
    patterns: tuple[str, ...],
    material: tuple[str, ...],
    *,
    changes: list[dict[str, object]] | None = None,
    covered: list[dict[str, object]] | None = None,
    uncovered: list[str] | None = None,
    state: str,
    gaps: list[str] | None = None,
) -> dict[str, object]:
    required = gaps or []
    return {
        "verdict": "block" if required else "pass",
        "state": state,
        "changed_paths": list(paths),
        "material_patterns": list(patterns),
        "material_paths": list(material),
        "changes": changes or [],
        "covered_paths": covered or [],
        "uncovered_paths": uncovered
        if uncovered is not None
        else ([] if covered else list(material)),
        "required_gaps": required,
        "advisory_gaps": [],
    }
