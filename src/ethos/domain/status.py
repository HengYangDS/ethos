"""Compose common governance and explicitly invoked product conformance."""

from dataclasses import dataclass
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
from ethos.adapters.repo.git_attributes import bound_documents
from ethos.adapters.repo.git_attributes import checkout_line_endings
from ethos.repository.paradigm.report import repository_paradigm_report

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from ethos.repository.registry.docs.registry import DocumentOrigins


@dataclass(frozen=True, slots=True)
class ParadigmInputs:
    """The three repository facts the paradigm report takes beside its tracked paths.

    One derivation for this module's two callers: `paradigm_inputs` fills every field, so a field
    added here breaks that derivation until it is derived. `paradigm_report_for` passes all three
    to `repository_paradigm_report`, `audit_for_root` passes them to `governance_audit`, and each
    report function takes them as its own named parameters, checked against its signature. A
    caller outside this module derives them itself, as the repair plan and the starter conformance
    do. Typed fields rather than a mapping, so a misspelt name fails at its call (review of
    2026-12-11 on the status-paradigm-report lane).
    """

    received_paths: frozenset[str]
    line_endings: Mapping[str, tuple[str, str]] | None
    retained_origins: DocumentOrigins | None


def paradigm_inputs(root: Path, tracked: tuple[str, ...]) -> ParadigmInputs:
    """Derive the report's repository facts: received paths, attributes, retained originals."""
    return ParadigmInputs(
        received_paths=frozenset(paradigm_received_paths(root, tracked)),
        line_endings=checkout_line_endings(root, tracked),
        retained_origins=observed_document_origins(root),
    )


def paradigm_report_for(root: Path) -> dict[str, object]:
    """Evaluate the repository paradigm over `root` with the shared inputs."""
    tracked = tracked_paths(root)
    inputs = paradigm_inputs(root, tracked)
    return repository_paradigm_report(
        root,
        tracked_paths=tracked,
        received_paths=inputs.received_paths,
        line_endings=inputs.line_endings,
        retained_origins=inputs.retained_origins,
    )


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
    inputs = paradigm_inputs(root, tracked)
    documents, received_documents = bound_documents(root)
    return repository_audit_module.governance_audit(
        root,
        openspec=openspec,
        commit_policy_observer=commit_policy_report,
        # `None` says Git refused the question (dubious ownership, a corrupt repository). The
        # docs-registry provider reads the pages on disk there, and this audit takes the same
        # answer, so the two cannot disagree. A root with no worktree, a bare repository, answers
        # with no page instead and raises at the commit policy while its revision batch is
        # unreadable, before the docs section is composed; where the policy declaration itself is
        # broken, that report returns and the docs section is composed with this answer, which is
        # the provider's own.
        tracked_documents=documents,
        received_documents=received_documents,
        tracked_paths=tracked,
        received_paths=inputs.received_paths,
        line_endings=inputs.line_endings,
        retained_origins=inputs.retained_origins,
    )


def product_audit(root: Path, *, openspec_mode: str = "shape") -> dict[str, object]:
    """Execute explicitly selected ETHOS product conformance, never infer identity."""
    reporter = openspec_governance_report if openspec_mode == "deep" else None
    documents = tuple(git_files(root, "*.md"))
    return repository_audit_module.repository_audit(
        root,
        openspec_mode=openspec_mode,
        openspec_reporter=reporter,
        tracked_documents=documents,
        openspec_shape=openspec_shape_report(root),
        commit_policy_observer=commit_policy_report,
        retained_origins=observed_document_origins(root),
        openspec_skills=openspec_owned_skills(root),
    )
