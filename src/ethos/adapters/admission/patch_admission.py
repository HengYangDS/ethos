"""Exact patch materialization and source/producer effect admission."""

import dataclasses
import shlex
from typing import TYPE_CHECKING

import ethos.adapters.process as process_adapter
from ethos.adapters.admission.patch_workspace import EFFECTS
from ethos.adapters.admission.patch_workspace import patch_applies
from ethos.adapters.admission.patch_workspace import patched_workspace
from ethos.adapters.openspec.lifecycle.root_repair import supporting_file_relocation
from ethos.adapters.openspec.relocation import active_change_relocation
from ethos.adapters.projections.compiler import render_projections
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_object import read_objects
from ethos.adapters.repo.git_patch import unified_patch_changes
from ethos.adapters.repo.profile import ProfilePostimage
from ethos.adapters.repo.profile import historical_repository_identity
from ethos.adapters.repo.profile import profile_postimage
from ethos.contracts.branch.roles import ROLE_WORK_LANE
from ethos.contracts.paradigm.declaration import binding_path
from ethos.contracts.verdict import report_verdict
from ethos.repository.policy.projections import PROJECTION_DECLARATIONS
from ethos.repository.policy.projections import Projection
from ethos.repository.policy.projections import projection_effect_gaps
from ethos.repository.policy.projections import projection_relations
from ethos.repository.policy.references.carriers import REFERENCE_CARRIERS
from ethos.repository.policy.references.closure import product_reference_gaps
from ethos.repository.policy.references.closure import runner_provided_references
from ethos.repository.policy.references.declarations import native_owned_references_from_files
from ethos.repository.policy.references.declarations import retained_ci_steps
from ethos.repository.policy.references.observation import ProductReferences
from ethos.repository.policy.references.observation import deleted_input_gaps
from ethos.repository.policy.references.observation import installed_distribution_modules
from ethos.repository.policy.references.observation import product_references_from_files
from ethos.repository.profile import INVALID_PROFILE_ERROR

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


_PAGE = next(carrier for carrier in REFERENCE_CARRIERS if carrier.name == "markdown")


def patch_admission(
    *,
    root: Path,
    requested_paths: tuple[str, ...],
    baseline_head: str,
    patch: str,
) -> dict[str, object]:
    """Validate a patch against its baseline scope and product closure."""
    if not patch:
        return {
            "verdict": "pass",
            "state": "not_requested",
            "reason": "not_requested",
            "baseline_head": baseline_head,
            "paths": [],
            "references": {},
            "reference_coverage": "not_evaluated",
        }
    changes, parse_gap = unified_patch_changes(root, patch)
    patch_paths = sorted({str(change["path"]) for change in changes})
    requested = sorted(set(requested_paths))
    reason = parse_gap
    if not reason and _request_cannot_be_the_patch(changes, requested):
        reason = "prewrite_patch_paths_mismatch"
    if not reason and not baseline_head:
        reason = "prewrite_patch_baseline_missing"
    if not reason and not patch_applies(root, patch, check_preimage=True):
        reason = "prewrite_patch_preimage_mismatch"
    references: dict[str, set[str]] = {}
    unknown: list[str] = []
    effects: dict[str, str] = {}
    outputs: list[str] = []
    profile = ProfilePostimage(gap="", profile_id="", metadata_repair=False)
    root_repair: dict[str, object] = {}
    relocation: dict[str, object] = {}
    observation: ProductReferences | None = None
    gaps: list[str] = []
    if not reason:
        try:
            baseline_files = _baseline_reference_files(root, baseline_head, changes)
            baseline_references = native_owned_references_from_files(
                baseline_files, distribution_modules=installed_distribution_modules(root)
            )
            (
                observation,
                gaps,
                unknown,
                effects,
                outputs,
                profile,
                root_repair,
                relocation,
            ) = _patch_references(
                root,
                patch,
                changes,
                context_files=baseline_files,
                declared_commands=baseline_references["command"],
                baseline=baseline_head,
                requested=requested,
            )
            references = observation.references
            # The paths of a patch are the ones that Git changed, a move's source among them.
            patch_paths = sorted(effects)
            reason = gaps[0] if gaps else ""
        except process_adapter.ProcessExecutionError:
            # A Git failure carries its own code and verdict; a signal is no patch refusal.
            raise
        except OSError, UnicodeError, ValueError:
            reason = "prewrite_patch_postimage_failed"
        else:
            if not reason:
                allowed = {
                    kind: baseline_references.get(kind, frozenset())
                    | frozenset(observation.runner_provided.get(kind, ()))
                    for kind in baseline_references
                }
                gaps = product_reference_gaps(allowed, {} if root_repair else references)
                reason = gaps[0] if gaps else ""
    success_reason = (
        "native_reference_relocation_preserved"
        if root_repair
        else "baseline_product_closure_matched"
    )
    return {
        "verdict": "block" if reason else "unknown" if unknown else "pass",
        "state": "blocked" if reason else "unknown" if unknown else "admitted",
        "reason": reason or (unknown[0] if unknown else success_reason),
        # Every refusal at once, so one admission names each declaration the baseline lacks.
        "required_gaps": list(dict.fromkeys([reason, *gaps])) if reason else [],
        "effects": effects,
        "origin_outputs": outputs,
        "unknown_inputs": unknown,
        "coverage": "changed_references_and_explicit_native_inputs",
        "reference_coverage": (
            "not_evaluated" if observation is None else "unknown" if unknown else "evaluated"
        ),
        "baseline_head": baseline_head,
        "paths": patch_paths,
        "references": {key: sorted(value) for key, value in references.items() if value},
        **({"profile_postimage_id": profile.profile_id} if profile.profile_id else {}),
        **({"profile_metadata_repair": True} if profile.metadata_repair else {}),
        **({"openspec_root_repair": root_repair} if root_repair else {}),
        **({"active_change_relocation": relocation} if relocation else {}),
    }


def profile_repair_scope(
    root: Path, *, role: str, requested_paths: tuple[str, ...], report: dict[str, object]
) -> dict[str, object]:
    """Admit only an exact, identity-preserving repair of an invalid profile."""
    path = binding_path("profile")
    candidate_id = report.get("profile_postimage_id")
    if role != ROLE_WORK_LANE:
        reason = "profile_repair_requires_work_lane"
    elif requested_paths != (path,):
        reason = "profile_repair_requires_single_profile_path"
    elif report.get("state") == "not_requested":
        reason = "profile_repair_exact_patch_required"
    elif report_verdict(report) != "pass":
        reason = str(report.get("reason") or "profile_repair_patch_unverified")
    elif report.get("effects") != {path: "modify"} or not candidate_id:
        reason = "profile_repair_valid_postimage_required"
    else:
        reason = _profile_repair_identity(root, report, candidate_id)
    action = (
        f"ethos lane status --root {shlex.quote(root.as_posix())} --json"
        if role != ROLE_WORK_LANE
        else patch_repair_action(root, (path,), report)
    )
    return {
        "verdict": "block" if reason else "pass",
        "state": "profile_repair",
        "reason": reason or "strict_profile_postimage_matched",
        "evidence_boundary": "exact_patch_strict_postimage_and_committed_identity_only",
        "changed_paths": list(requested_paths),
        "material_paths": [path] if not reason else [],
        "required_gaps": [INVALID_PROFILE_ERROR, reason] if reason else [],
        "next_action": action if reason else "",
    }


def _profile_repair_identity(root: Path, report: dict[str, object], candidate_id: object) -> str:
    """Name why the committed identity differs from the candidate, or empty when it matches."""
    try:
        prior_id = historical_repository_identity(
            root, tree_ref=str(report.get("baseline_head") or "")
        )
    except process_adapter.ProcessExecutionError:
        # A signalled Git is no identity answer; propagate its own code and verdict.
        raise
    except OSError, ValueError:
        return "profile_repair_identity_unavailable"
    return "" if prior_id == f"repository:{candidate_id}" else "profile_repair_identity_changed"


def patch_repair_action(root: Path, requested: tuple[str, ...], report: dict[str, object]) -> str:
    """Select a source observation or corrected exact patch, never a blind replay."""
    reason = str(report.get("reason") or "")
    repair_paths = set(requested)
    if reason.startswith("projection_ownership_unknown:"):
        repair_paths.update(path for path in PROJECTION_DECLARATIONS if path in reason)
    if reason.startswith("deleted_input:"):
        repair_paths.add(reason.split(":", 3)[2])
    elif reason.startswith("deleted_input_observation_unknown:"):
        repair_paths.add(reason.split(":", 2)[1])
    command = shlex.join(
        (
            "ethos",
            "lane",
            "prewrite",
            *sorted(repair_paths),
            "--root",
            root.as_posix(),
            "--editor-root",
            root.as_posix(),
            "--require-editor-root",
        )
    )
    return command + " --patch <repaired-patch-file> --json"


def projection_preimages(root: Path, head: str) -> dict[str, str]:
    """Read exact committed producer declarations even when their work copies vanished."""
    if not head:
        return {}
    return {
        path: completed.stdout
        for path in PROJECTION_DECLARATIONS
        if (completed := run_git(root, "show", f"{head}:{path}", check=False)).returncode == 0
    }


def _baseline_reference_files(
    root: Path, head: str, changes: list[dict[str, object]]
) -> dict[str, str]:
    """Read declared carriers and the changed pages in one object batch, with exact newlines."""
    pages = frozenset(filter(_PAGE.matches, (str(change["old_path"]) for change in changes)))
    return {
        path: text
        for path, text in _object_files(root, head, pages).items()
        if any(carrier.matches(path) for carrier in REFERENCE_CARRIERS)
    }


def _object_files(
    root: Path,
    revision: str,
    extra_paths: frozenset[str] = frozenset(),
    *,
    environment: Mapping[str, str] | None = None,
) -> dict[str, str]:
    def read_text_objects(entries: dict[str, str]) -> dict[str, str]:
        return dict(
            zip(
                entries,
                (
                    blob.decode("utf-8")
                    for blob in read_objects(root, tuple(entries.values()), environment=environment)
                ),
                strict=True,
            )
        )

    if not revision:
        return {}
    records = run_git(root, "ls-tree", "-r", "-z", revision, text=False, env=environment).stdout
    entries = {}
    for record in filter(None, records.split(b"\0")):
        metadata, raw_path = record.split(b"\t", 1)
        mode, kind, oid = metadata.split()
        if kind == b"blob" and mode in {b"100644", b"100755"}:
            entries[raw_path.decode("utf-8")] = oid.decode("ascii")
    selected = {
        path: oid
        for path, oid in entries.items()
        if path in extra_paths
        or any(
            carrier.name != "markdown" and carrier.matches(path) for carrier in REFERENCE_CARRIERS
        )
    }
    files = read_text_objects(selected)
    producers = projection_relations(files)
    dependent = {path for item in producers for path in item.materials}
    files.update(
        read_text_objects(
            {path: entries[path] for path in sorted(dependent - files.keys()) if path in entries}
        )
    )
    return files


def staged_artifact_admission(
    root: Path, baseline: str, *, index_env: Mapping[str, str] | None = None
) -> dict[str, object]:
    """Observe the prospective index tree; working files never substitute for staged bytes."""
    selected = run_git(root, "write-tree", check=False, env=index_env)
    if selected.returncode:
        return {
            "verdict": "unknown",
            "reason": "staged_tree_unavailable",
            "effects": {},
            "observation": {
                "command": list(selected.args),
                "exit_code": selected.returncode,
                "stderr": selected.stderr,
            },
        }
    tree = selected.stdout.strip()
    try:
        before = _object_files(root, baseline)
        prior_paths = frozenset(
            path for item in projection_relations(before) for path in item.materials
        )
        after = _object_files(root, tree, prior_paths, environment=index_env)
        effects = _indexed_effects(root, index_env=index_env)
        relocation = active_change_relocation(
            root, None, effects, baseline=baseline, tree=tree, environment=index_env
        )
        postimages = {path: after.get(path) for path in effects}
        # Non-carrier changes have no text observation, but are not deletions.
        postimages = {
            path: value
            for path, value in postimages.items()
            if path in before or path in after or effects[path] == "delete"
        }
        gaps, unknown = _effect_gaps(root, projection_relations(before), after, postimages)
        profile_gap, _, _ = profile_postimage(root, postimages)
        if profile_gap:
            gaps.insert(0, profile_gap)
    except process_adapter.ProcessExecutionError:
        raise
    except (OSError, ValueError, UnicodeError) as exc:
        return {
            "verdict": "block"
            if str(exc) == "openspec_active_change_relocation_unverified"
            else "unknown",
            "reason": f"staged_artifact_observation_unknown:{exc}",
            "effects": {},
        }
    reason = gaps[0] if gaps else unknown[0] if unknown else "staged_artifact_effects_matched"
    report = {
        "verdict": "block" if gaps else "unknown" if unknown else "pass",
        "reason": reason,
        "effects": effects,
        "index_tree": tree,
        "baseline_head": baseline,
        "origin_outputs": sorted(
            {item.output for item in (*projection_relations(before), *projection_relations(after))}
        ),
        "required_gaps": [*gaps, *unknown],
        **({"active_change_relocation": relocation} if relocation else {}),
    }
    return revalidate_staged_admission(root, report, index_env=index_env)


def revalidate_staged_admission(
    root: Path, report: dict[str, object], *, index_env: Mapping[str, str] | None = None
) -> dict[str, object]:
    """Fence an observed index result at its consuming admission boundary."""
    if not report.get("index_tree"):
        return report
    coordinates = (
        ("tree", "index_tree", ("write-tree",)),
        ("head", "baseline_head", ("rev-parse", "--verify", "HEAD")),
    )
    for name, field, args in coordinates:
        observed = run_git(root, *args, check=False, env=index_env)
        if observed.returncode or observed.stdout.strip() != report[field]:
            gap = f"staged_{name}_changed_during_admission"
            previous = report.get("required_gaps", [])
            gaps = list(previous) if isinstance(previous, list) else []
            return {
                **report,
                "verdict": "block",
                "reason": gap,
                "required_gaps": list(dict.fromkeys([gap, *gaps])),
                "observation": {
                    "command": list(observed.args),
                    "exit_code": observed.returncode,
                    "stdout": observed.stdout,
                    "stderr": observed.stderr,
                },
            }
    return report


def _indexed_effects(root: Path, *, index_env: Mapping[str, str] | None = None) -> dict[str, str]:
    """Read exact index effects without rename heuristics or working-tree postimages."""
    statuses = run_git(
        root, "diff", "--cached", "--name-status", "--no-renames", "-z", check=False, env=index_env
    )
    if statuses.returncode:
        message = "staged_diff_unavailable"
        raise ValueError(message)
    parts = statuses.stdout.rstrip("\0").split("\0") if statuses.stdout else []
    if len(parts) % 2:
        message = "staged_diff_invalid"
        raise ValueError(message)
    return {
        path: EFFECTS.get(kind, "modify")
        for kind, path in zip(parts[::2], parts[1::2], strict=True)
    }


def _request_cannot_be_the_patch(changes: list[dict[str, object]], requested: list[str]) -> bool:
    """Tell, before the patch is applied, that the request is not the paths that it changes.

    Every named path is requested, and nothing beyond the named paths and the places of their
    preimages. Which of those the patch changes is observed in the workspace, and the request
    must then equal them.
    """
    named = {str(change["path"]) for change in changes}
    sources = {str(change["old_path"]) for change in changes} - {"/dev/null"}
    return not named <= set(requested) <= named | sources


def _patch_references(
    root: Path,
    patch: str,
    changes: list[dict[str, object]],
    *,
    context_files: dict[str, str],
    baseline: str,
    requested: list[str],
    declared_commands: tuple[str, ...] | frozenset[str] = (),
) -> tuple[
    ProductReferences,
    list[str],
    list[str],
    dict[str, str],
    list[str],
    ProfilePostimage,
    dict[str, object],
    dict[str, object],
]:
    with patched_workspace(root, patch, changes) as (workspace, postimages, effects):
        # A move's source is a changed path: a request that lacks it leaves its deletion unjudged.
        scope = [] if sorted(effects) == requested else ["prewrite_patch_paths_mismatch"]
        files = {
            path: text
            for path, text in postimages.items()
            if text is not None and any(carrier.matches(path) for carrier in REFERENCE_CARRIERS)
        }
        context = {path: text for path, text in context_files.items() if path not in postimages}
        context.update(files)
        observation = dataclasses.replace(
            product_references_from_files(
                files,
                context_files=context,
                held_pages=_held_pages(changes, effects, context_files),
                declared_commands=declared_commands,
                include_declarations=False,
                retained_steps=retained_ci_steps(context_files),
            ),
            runner_provided=runner_provided_references(context_files, files),
        )
        gaps, unknown, outputs = _source_effect_gaps(root, context_files, postimages)
        unknown.extend(f"reference_carrier_unknown:{path}" for path in observation.unknown_paths)
        profile = profile_postimage(root, postimages)
        if profile.gap:
            gaps.insert(0, profile.gap)
        if scope:
            return observation, scope + gaps, unknown, effects, outputs, profile, {}, {}
        root_repair = supporting_file_relocation(root, postimages, postimage_root=workspace)
        relocation = active_change_relocation(root, workspace, effects, baseline=baseline)
        return observation, gaps, unknown, effects, outputs, profile, root_repair, relocation


def _held_pages(
    changes: list[dict[str, object]], effects: dict[str, str], baseline_files: dict[str, str]
) -> dict[str, tuple[str, str]]:
    """Return the baseline path and text of each changed page, by the page's path after the patch.

    A page shows a command and runs none, so a line that the patch leaves alone is not the patch's;
    a page that the patch turns into a script is no page any more, and a copy is a page of its own.
    A pipeline, a script or a module runs what it names: a patch of one answers for all of it.
    """
    pairs = ((str(change["path"]), str(change["old_path"])) for change in changes)
    return {
        path: (old, baseline_files[old])
        for path, old in pairs
        if old in baseline_files
        and (old == path or effects.get(old) == "delete")
        and all(map(_PAGE.matches, (path, old)))
    }


def _source_effect_gaps(
    root: Path,
    context_files: dict[str, str],
    postimages: dict[str, str | None],
) -> tuple[list[str], list[str], list[str]]:
    """Read each effective input once per invocation, then overlay exact postimages."""
    effective = {
        path: (root / path).read_text(encoding="utf-8")
        for path in context_files
        if (root / path).is_file() and (root / path).resolve().is_relative_to(root.resolve())
    }
    for path in PROJECTION_DECLARATIONS.keys() - effective.keys():
        source = root / path
        if source.is_file():
            if not source.resolve().is_relative_to(root.resolve()):
                msg = f"projection_input_outside_root:{path}"
                raise ValueError(msg)
            effective[path] = source.read_text(encoding="utf-8")
    before = _prior_projection_relations(context_files, effective, postimages)
    effective.update({path: text for path, text in postimages.items() if text is not None})
    deleted = frozenset(path for path, text in postimages.items() if text is None)
    for path in deleted:
        effective.pop(path, None)
    after = projection_relations(effective)
    materials = {path for relation in (*before, *after) for path in relation.materials}
    for path in sorted(materials - effective.keys() - postimages.keys()):
        source = root / path
        if source.is_file():
            if not source.resolve().is_relative_to(root.resolve()):
                msg = f"projection_input_outside_root:{path}"
                raise ValueError(msg)
            effective[path] = source.read_text(encoding="utf-8")
    gaps, unknown = _effect_gaps(root, before, effective, postimages)
    return gaps, unknown, sorted({item.output for item in (*before, *after)})


def _prior_projection_relations(
    baseline: dict[str, str], current: dict[str, str], postimages: dict[str, str | None]
) -> tuple[Projection, ...]:
    """Retain known owners while an exact patch repairs invalid working syntax."""
    observed = list(projection_relations(baseline))
    for path in PROJECTION_DECLARATIONS.keys() & current.keys():
        try:
            observed.extend(projection_relations({path: current[path]}))
        except ValueError:
            if path not in postimages:
                raise
    return tuple(dict.fromkeys(observed))


def _effect_gaps(
    root: Path,
    before: tuple[Projection, ...],
    effective: dict[str, str],
    postimages: dict[str, str | None],
) -> tuple[list[str], list[str]]:
    """Evaluate producer consistency and surviving consumers once for every input plane."""
    after = projection_relations(effective)
    deleted = frozenset(path for path, value in postimages.items() if value is None)
    compiled = render_projections(root, after, effective, postimages)
    gaps = projection_effect_gaps(before, after, effective, postimages, compiled)
    dangling, unknown = deleted_input_gaps(effective, deleted)
    return sorted({*gaps, *dangling}), unknown
