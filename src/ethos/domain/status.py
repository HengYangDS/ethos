"""Compose common governance and explicitly invoked product conformance."""

from typing import TYPE_CHECKING

import ethos.repository.audit as repository_audit_module
from ethos.adapters.gates.native.inputs import paradigm_received_paths
from ethos.adapters.openspec.commitment import openspec_profile_enabled
from ethos.adapters.openspec.configuration import openspec_owned_skills
from ethos.adapters.openspec.governance import openspec_governance_report
from ethos.adapters.openspec.observation import openspec_shape_report
from ethos.adapters.repo.commit.admission import commit_policy_report
from ethos.adapters.repo.content.observation import observed_document_origins
from ethos.adapters.repo.git import git_files
from ethos.adapters.repo.git import tracked_paths
from ethos.adapters.repo.git_attributes import checkout_line_endings
from ethos.repository.paradigm.report import repository_paradigm_report

if TYPE_CHECKING:
    from pathlib import Path


def paradigm_inputs(root: Path, tracked: tuple[str, ...]) -> dict[str, object]:
    """The paradigm report's inputs, derived one way for every caller.

    The report takes four repository facts beside the tracked paths: the paths Git attributes mark
    received, each path's effective `text`/`eol` attributes, and the retained originals the
    observation verifies. `audit_for_root` passed them to `governance_audit` and `status` derived
    them again at its own call site, so an input later added to one caller would have been silently
    missed by the other (review of 2026-12-11 on the status-paradigm-report lane).
    """
    return {
        "received_paths": paradigm_received_paths(root, tracked),
        "line_endings": checkout_line_endings(root, tracked),
        "retained_origins": observed_document_origins(root),
    }


def paradigm_report_for(root: Path) -> dict[str, object]:
    """Evaluate the repository paradigm over `root` with the shared inputs."""
    tracked = tracked_paths(root)
    return repository_paradigm_report(root, tracked_paths=tracked, **paradigm_inputs(root, tracked))


def audit_for_root(
    root: Path, *, openspec_mode: str = "shape", openspec: dict[str, object] | None = None
) -> dict[str, object]:
    """Evaluate common obligations independently of proof-gate representation."""
    if openspec is None:
        openspec = (
            (
                openspec_governance_report(root)
                if openspec_mode == "deep"
                else openspec_shape_report(root)
            )
            if openspec_profile_enabled(root)
            else {"verdict": "pass", "state": "not_applicable", "required_gaps": []}
        )
    tracked = tracked_paths(root)
    return repository_audit_module.governance_audit(
        root,
        openspec=openspec,
        commit_policy_observer=commit_policy_report,
        tracked_documents=tuple(git_files(root, "*.md")),
        tracked_paths=tracked,
        **paradigm_inputs(root, tracked),
    )


def product_audit(root: Path, *, openspec_mode: str = "shape") -> dict[str, object]:
    """Execute explicitly selected ETHOS product conformance, never infer identity."""
    reporter = openspec_governance_report if openspec_mode == "deep" else None
    return repository_audit_module.repository_audit(
        root,
        openspec_mode=openspec_mode,
        openspec_reporter=reporter,
        tracked_documents=tuple(git_files(root, "*.md")),
        openspec_shape=openspec_shape_report(root),
        commit_policy_observer=commit_policy_report,
        retained_origins=observed_document_origins(root),
        openspec_skills=openspec_owned_skills(root),
    )
